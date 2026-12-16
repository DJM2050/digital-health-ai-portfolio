"""Small dependency-free logistic regression with persisted standardization."""
from __future__ import annotations
import math
from .data import FEATURES

def sigmoid(z: float) -> float:
    z = max(-35.0, min(35.0, z))
    return 1.0 / (1.0 + math.exp(-z))

class LogisticRiskModel:
    def __init__(self, learning_rate: float = 0.08, epochs: int = 1200, l2: float = 0.002):
        self.learning_rate, self.epochs, self.l2 = learning_rate, epochs, l2
        self.means: list[float] = []
        self.scales: list[float] = []
        self.weights: list[float] = []
        self.intercept = 0.0

    def _matrix(self, rows):
        return [[float(r["features"][f]) for f in FEATURES] for r in rows]

    def fit(self, rows: list[dict]) -> "LogisticRiskModel":
        if len(rows) < 2:
            raise ValueError("at least two training rows are required")
        x = self._matrix(rows); y = [int(r["supply_interruption_within_30d"]) for r in rows]
        width = len(FEATURES)
        self.means = [sum(row[j] for row in x)/len(x) for j in range(width)]
        self.scales = []
        for j in range(width):
            variance = sum((row[j]-self.means[j])**2 for row in x)/len(x)
            self.scales.append(math.sqrt(variance) or 1.0)
        z = [[(row[j]-self.means[j])/self.scales[j] for j in range(width)] for row in x]
        self.weights = [0.0]*width; self.intercept = 0.0
        for _ in range(self.epochs):
            grad = [0.0]*width; bias_grad = 0.0
            for row, target in zip(z, y):
                error = sigmoid(self.intercept + sum(a*b for a,b in zip(row,self.weights))) - target
                bias_grad += error
                for j in range(width): grad[j] += error*row[j]
            rate = self.learning_rate/len(z)
            self.intercept -= rate*bias_grad
            for j in range(width):
                self.weights[j] -= rate*(grad[j] + self.l2*self.weights[j])
        return self

    def predict_proba(self, rows: list[dict]) -> list[float]:
        if not self.weights:
            raise RuntimeError("model is not fitted")
        result=[]
        for row in self._matrix(rows):
            z=[(row[j]-self.means[j])/self.scales[j] for j in range(len(FEATURES))]
            result.append(sigmoid(self.intercept + sum(a*b for a,b in zip(z,self.weights))))
        return result

    def to_dict(self) -> dict:
        return {"model_type":"logistic_regression","features":list(FEATURES),"means":self.means,"scales":self.scales,"weights":self.weights,"intercept":self.intercept,"threshold":0.5}
