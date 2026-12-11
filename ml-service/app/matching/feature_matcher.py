from dataclasses import dataclass
from app.features.feature_extractor import ObjectFeatures
from app.matching.similarity import colour_similarity, shape_similarity, texture_similarity


@dataclass
class MatchScore:
    """Detailed feature similarity breakdown between a candidate and a reference."""

    total: float
    colour: float
    shape: float
    texture: float


class FeatureMatcher:
    """Computes weighted multi-feature similarity between candidates and references."""

    def __init__(
        self,
        colour_weight: float = 0.50,
        shape_weight: float = 0.28,
        texture_weight: float = 0.22,
    ) -> None:
        self.colour_weight = colour_weight
        self.shape_weight = shape_weight
        self.texture_weight = texture_weight

    def match(self, candidate: ObjectFeatures, reference: ObjectFeatures) -> MatchScore:
        """Return weighted similarity score in [0, 1]."""
        c_sim = colour_similarity(candidate.colour, reference.colour)
        s_sim = shape_similarity(candidate.shape, reference.shape)
        t_sim = texture_similarity(candidate.texture, reference.texture)
        total = (
            self.colour_weight * c_sim
            + self.shape_weight * s_sim
            + self.texture_weight * t_sim
        )
        return MatchScore(
            total=round(total, 4),
            colour=round(c_sim, 4),
            shape=round(s_sim, 4),
            texture=round(t_sim, 4),
        )
