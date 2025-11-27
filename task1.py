from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, regexp_replace
from pyspark.ml.feature import Tokenizer, StopWordsRemover, HashingTF, IDF
from pyspark.ml.classification import LogisticRegression
from pyspark.ml import Pipeline

spark = SparkSession.builder.appName("EMPI-LB3").getOrCreate()

data = spark.read.csv("spam-filtered.csv", header=True, inferSchema=True)

cleaned = data.withColumn("message",
    lower(regexp_replace(col("message"), "[^a-zA-Z ]", ""))
)

cleaned = cleaned.withColumn("label",
    (col("label") == "spam").cast("int")
)

tokenizer = Tokenizer(inputCol="message", outputCol="words")
remover = StopWordsRemover(inputCol="words", outputCol="filtered")
tf = HashingTF(numFeatures=3000, inputCol="filtered", outputCol="rawFeatures")
idf = IDF(inputCol="rawFeatures", outputCol="features")
lr = LogisticRegression(featuresCol="features", labelCol="label")
pipeline = Pipeline(stages=[tokenizer, remover, tf, idf, lr])

train, test = cleaned.randomSplit([0.8, 0.2], seed=44)
model = pipeline.fit(train)

predictions = model.transform(test)
predictions.select("message", "label", "prediction").show(10, truncate=False)

new_message = spark.createDataFrame(
    [
        ("Congratulations! You won free tickets today!",),
        ("Hi, how are you?",)
    ],
    ["message"]
)

result = model.transform(new_message)
result.select("message", "prediction", "probability").show(truncate=False)

