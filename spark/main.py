from pyspark.sql import SparkSession
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.regression import GBTRegressor, RandomForestRegressor, LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.ml import Pipeline
from pyspark.sql import functions as F
import pandas as pd

spark = SparkSession.builder \
    .appName("RealEstatePriceAnalysis") \
    .config("spark.jars", "/app/postgresql-42.7.14.jar") \
    .getOrCreate()

jdbc_url = "jdbc:postgresql://host.docker.internal:5432/cursach"
connection_properties = {
    "user": "postgres",
    "password": "postgres",
    "driver": "org.postgresql.Driver"
}

print("Читаем данные из PostgreSQL...")
df = spark.read.jdbc(url=jdbc_url, table="listings_clean", properties=connection_properties)

df = df.select(
    "log_price", "metro_station", "minutes_to_metro",
    "region", "number_of_rooms", "area", "floor_ratio",
    "living_ratio", "kitchen_ratio", "is_first_floor", "is_last_floor", "renovation"
)

indexer_metro = StringIndexer(inputCol="metro_station", outputCol="metro_index", handleInvalid="keep")
indexer_renov = StringIndexer(inputCol="renovation", outputCol="renov_index", handleInvalid="keep")
encoder_metro = OneHotEncoder(inputCol="metro_index", outputCol="metro_vec")
encoder_renov = OneHotEncoder(inputCol="renov_index", outputCol="renov_vec")

assembler = VectorAssembler(
    inputCols=["minutes_to_metro", "number_of_rooms", "area", "floor_ratio",
               "living_ratio", "kitchen_ratio", "is_first_floor", "is_last_floor",
               "metro_vec", "renov_vec"],
    outputCol="features"
)

models = {
    "LinearRegression": LinearRegression(featuresCol="features", labelCol="log_price", regParam=0.1),
    "RandomForest": RandomForestRegressor(featuresCol="features", labelCol="log_price", numTrees=50, maxDepth=5),
    "GBT": GBTRegressor(featuresCol="features", labelCol="log_price", maxIter=50, maxDepth=5),
}

train_data, test_data = df.randomSplit([0.8, 0.2], seed=42)

evaluator_rmse = RegressionEvaluator(labelCol="log_price", predictionCol="prediction", metricName="rmse")
evaluator_r2 = RegressionEvaluator(labelCol="log_price", predictionCol="prediction", metricName="r2")

metrics_rows = []
best_model = None
best_r2 = -1

for name, regressor in models.items():
    print(f"\nОбучение {name}...")
    pipeline = Pipeline(stages=[indexer_metro, indexer_renov, encoder_metro, encoder_renov, assembler, regressor])
    model = pipeline.fit(train_data)
    preds = model.transform(test_data)
    rmse = evaluator_rmse.evaluate(preds)
    r2 = evaluator_r2.evaluate(preds)
    print(f"{name}: RMSE={rmse:.4f}, R2={r2:.4f}")
    metrics_rows.append({"model_name": name, "rmse": float(rmse), "r2": float(r2)})
    if r2 > best_r2:
        best_r2 = r2
        best_model = model

metrics_df = spark.createDataFrame(pd.DataFrame(metrics_rows))
metrics_df.write.jdbc(url=jdbc_url, table="model_metrics", mode="overwrite", properties=connection_properties)
print("\nМетрики записаны в model_metrics.")


gbt_model = best_model.stages[-1]
if hasattr(gbt_model, "featureImportances"):
    importances = gbt_model.featureImportances


    row = best_model.transform(test_data).select("metro_vec", "renov_vec").first()
    k_metro = len(row["metro_vec"].toArray())
    k_renov = len(row["renov_vec"].toArray())
    print(f"\nРазмерность metro_vec: {k_metro}, renov_vec: {k_renov}")

    numeric_names = ["minutes_to_metro", "number_of_rooms", "area", "floor_ratio",
                     "living_ratio", "kitchen_ratio", "is_first_floor", "is_last_floor"]
    fi_rows = [{"feature": n, "importance": float(importances[i])} for i, n in enumerate(numeric_names)]

    metro_weight = sum(float(importances[8 + i]) for i in range(k_metro))
    fi_rows.append({"feature": "metro_station_total", "importance": metro_weight})

    renov_weight = sum(float(importances[8 + k_metro + i]) for i in range(k_renov))
    fi_rows.append({"feature": "renovation_total", "importance": renov_weight})

    fi_df = spark.createDataFrame(pd.DataFrame(fi_rows))
    fi_df.write.jdbc(url=jdbc_url, table="feature_importance", mode="overwrite", properties=connection_properties)
    print("Feature Importance записана в feature_importance (метро и ремонт раздельно).")


print("\nСтроим PDP для minutes_to_metro...")
base = test_data.limit(200)
pdp_rows = []
for m in [0, 5, 10, 15, 20, 25, 30, 35, 40]:
    tmp = base.withColumn("minutes_to_metro", F.lit(float(m)))
    pred = best_model.transform(tmp)
    avg_pred = pred.agg({"prediction": "avg"}).collect()[0][0]
    pdp_rows.append({"minutes": float(m), "prediction": float(avg_pred)})
    print(f"minutes={m}: prediction={avg_pred:.4f}")

pdp_df = spark.createDataFrame(pd.DataFrame(pdp_rows))
pdp_df.write.jdbc(url=jdbc_url, table="pdp_minutes", mode="overwrite", properties=connection_properties)
print("PDP записан в pdp_minutes.")

spark.stop()
print("Готово.")