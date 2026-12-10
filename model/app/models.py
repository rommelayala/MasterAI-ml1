import json
from pathlib import Path

import joblib
import numpy as np

from txcommon import env

REGISTRY_DIR = Path(env("REGISTRY_DIR", "registry"))
METADATA_FILE, ARTIFACT = "metadata.json", "model.joblib"


class RiskModel:
    """Wraps a sklearn estimator + the stats needed to explain a prediction."""

    def __init__(self, estimator, feature_names, mean, std, importances):
        self.estimator = estimator
        self.feature_names = feature_names
        self.mean, self.std, self.importances = mean, std, importances

    def predict_proba(self, X):
        return self.estimator.predict_proba(np.asarray(X, dtype="float32"))[:, 1]

    def reasons(self, X, top=3):
        """Top variables by (global importance x how unusual this value is): a simple, honest explanation."""
        X = np.asarray(X, dtype="float32")
        z = np.abs((X - self.mean) / self.std)
        contribution = z * self.importances
        out = []
        for row, zr in zip(contribution, z):
            idx = np.argsort(row)[::-1][:top]
            out.append([{"variable": self.feature_names[i], "z_score": round(float(zr[i]), 2),
                         "importance": round(float(self.importances[i]), 4)} for i in idx])
        return out


class ModelRegistry:
    def __init__(self, root=REGISTRY_DIR):
        self.root = Path(root)

    def _folder(self, version):
        return self.root / version

    def exists(self, version):
        return (self._folder(version) / METADATA_FILE).exists()

    def versions(self):
        return sorted(p.name for p in self.root.iterdir() if self.exists(p.name)) if self.root.exists() else []

    def metadata(self, version):
        if not self.exists(version):
            raise FileNotFoundError(f"Model version '{version}' not found in {self.root}")
        return json.loads((self._folder(version) / METADATA_FILE).read_text())

    def load(self, version):
        meta = self.metadata(version)
        return joblib.load(self._folder(version) / ARTIFACT), meta

    def save(self, version, model, metadata):
        folder = self._folder(version)
        folder.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, folder / ARTIFACT)
        full = {**metadata, "version": version}
        (folder / METADATA_FILE).write_text(json.dumps(full, indent=2))
        return full
