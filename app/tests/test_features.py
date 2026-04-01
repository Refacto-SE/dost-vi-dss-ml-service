"""
Tests for feature engineering module.
"""

import numpy as np
import pandas as pd
import pytest

from app.ml.features import FeaturePipeline, FeatureRegistry
from app.ml.features.builders.organizational import OrganizationalFeatureBuilder


class TestOrganizationalFeatureBuilder:
    """Test organizational feature builder."""

    @pytest.fixture
    def sample_data(self):
        """Create sample organizational data."""
        return pd.DataFrame(
            {
                "profit_status": ["profit", "non-profit", "profit", "profit"],
                "organization_type": ["corp", "ngo", "corp", "startup"],
                "enterprise_type": ["small", "medium", "small", "micro"],
                "years_operated": [5, 10, 3, 1],
                "total_workers": [50, 100, 20, 5],
                "ifund": [100000, 200000, 50000, 10000],
                "total_project_cost": [500000, 1000000, 250000, 50000],
                "proponent_equity": [100000, 300000, 50000, 10000],
                "rate_of_refund_rate": [0.8, 0.9, 0.7, 0.6],
                "Status": ["Approved", "Approved", "Rejected", "Pending"],
            }
        )

    def test_builder_initialization(self):
        """Test builder can be initialized."""
        builder = OrganizationalFeatureBuilder()
        assert builder.name == "organizational"
        assert not builder.is_fitted

    def test_builder_fit(self, sample_data):
        """Test builder fitting."""
        builder = OrganizationalFeatureBuilder()
        builder.fit(sample_data)

        assert builder.is_fitted
        assert len(builder.label_encoders) > 0
        assert builder.scaler is not None

    def test_builder_transform(self, sample_data):
        """Test builder transformation."""
        builder = OrganizationalFeatureBuilder()
        builder.fit(sample_data)
        features = builder.transform(sample_data)

        # Check output shape
        assert features.shape[0] == len(sample_data)
        assert features.shape[1] == len(builder.available_features)

        # Check all values are numeric
        assert features.dtypes.apply(lambda x: np.issubdtype(x, np.number)).all()

    def test_builder_fit_transform(self, sample_data):
        """Test builder fit_transform."""
        builder = OrganizationalFeatureBuilder()
        features = builder.fit_transform(sample_data)

        assert builder.is_fitted
        assert features.shape[0] == len(sample_data)

    def test_builder_get_feature_names(self, sample_data):
        """Test getting feature names."""
        builder = OrganizationalFeatureBuilder()
        builder.fit(sample_data)
        feature_names = builder.get_feature_names()

        assert isinstance(feature_names, list)
        assert len(feature_names) > 0


class TestFeatureRegistry:
    """Test feature registry."""

    def test_registry_auto_discovery(self):
        """Test that registry auto-discovers builders."""
        builders = FeatureRegistry.list_builders()
        assert "organizational" in builders

    def test_registry_get_builder(self):
        """Test getting builder from registry."""
        builder_class = FeatureRegistry.get_builder("organizational")
        assert builder_class is OrganizationalFeatureBuilder

    def test_registry_get_invalid_builder(self):
        """Test getting invalid builder raises error."""
        with pytest.raises(KeyError):
            FeatureRegistry.get_builder("nonexistent")


class TestFeaturePipeline:
    """Test feature pipeline."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data."""
        return pd.DataFrame(
            {
                "profit_status": ["profit", "non-profit", "profit"],
                "organization_type": ["corp", "ngo", "corp"],
                "enterprise_type": ["small", "medium", "small"],
                "years_operated": [5, 10, 3],
                "total_workers": [50, 100, 20],
                "ifund": [100000, 200000, 50000],
                "total_project_cost": [500000, 1000000, 250000],
                "proponent_equity": [100000, 300000, 50000],
                "rate_of_refund_rate": [0.8, 0.9, 0.7],
                "Status": ["Approved", "Approved", "Rejected"],
            }
        )

    def test_pipeline_initialization(self):
        """Test pipeline can be initialized."""
        pipeline = FeaturePipeline()
        assert len(pipeline.builders) > 0

    def test_pipeline_with_specific_builders(self):
        """Test pipeline with specific builders."""
        pipeline = FeaturePipeline(builder_names=["organizational"])
        assert len(pipeline.builders) == 1
        assert "organizational" in pipeline.builders

    def test_pipeline_fit(self, sample_data):
        """Test pipeline fitting."""
        pipeline = FeaturePipeline(builder_names=["organizational"])
        pipeline.fit(sample_data)

        assert pipeline.is_fitted
        assert all(b.is_fitted for b in pipeline.builders.values())

    def test_pipeline_transform(self, sample_data):
        """Test pipeline transformation."""
        pipeline = FeaturePipeline(builder_names=["organizational"])
        pipeline.fit(sample_data)
        features = pipeline.transform(sample_data)

        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)

    def test_pipeline_fit_transform(self, sample_data):
        """Test pipeline fit_transform."""
        pipeline = FeaturePipeline(builder_names=["organizational"])
        features = pipeline.fit_transform(sample_data)

        assert pipeline.is_fitted
        assert isinstance(features, pd.DataFrame)

    def test_pipeline_get_feature_names(self, sample_data):
        """Test getting all feature names."""
        pipeline = FeaturePipeline(builder_names=["organizational"])
        pipeline.fit(sample_data)
        feature_names = pipeline.get_feature_names()

        assert isinstance(feature_names, list)
        assert len(feature_names) > 0

    def test_pipeline_not_fitted_error(self, sample_data):
        """Test error when transforming without fitting."""
        pipeline = FeaturePipeline(builder_names=["organizational"])

        with pytest.raises(RuntimeError, match="Pipeline must be fitted"):
            pipeline.transform(sample_data)
