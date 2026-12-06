"""Represent seating-console context as sparse, signed hashed indicators."""
from sklearn.feature_extraction import FeatureHasher

DIMENSIONS = 512


def indicators(row):
    layout, zone, channel = row["layout"], row["zone"], row["channel"]
    return [
        f"layout={layout}",
        f"channel={channel}",
        f"zone={zone}",
        f"section={row['section']}",
        f"layout+channel={layout}|{channel}",
        f"zone+channel={zone}|{channel}",
        f"layout+zone+channel={layout}|{zone}|{channel}",
    ]


def encode(rows):
    hasher = FeatureHasher(n_features=DIMENSIONS, input_type="string", alternate_sign=True)
    return hasher.transform(map(indicators, rows))
