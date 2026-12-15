import joblib

artifact = joblib.load("models/quantforge_ml_v1.joblib")

print("Artifact type:", type(artifact))

if isinstance(artifact, dict):
    for key, value in artifact.items():
        print(key, ":", value)
else:
    print(artifact)