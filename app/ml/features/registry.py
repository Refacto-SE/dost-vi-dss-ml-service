"""
Feature builder registry.
Auto-discovers and registers all feature builders from the builders package.
"""

import importlib
import inspect
import logging
import pkgutil
from pathlib import Path
from typing import Dict, List, Type

from app.ml.features.base import BaseFeatureBuilder

logger = logging.getLogger(__name__)


class FeatureRegistry:
    """
    Registry for feature builders.

    Auto-discovers all classes in the builders package that inherit
    from BaseFeatureBuilder and makes them available for the pipeline.
    """

    _builders: Dict[str, Type[BaseFeatureBuilder]] = {}

    @classmethod
    def register(cls, builder_class: Type[BaseFeatureBuilder]) -> None:
        """
        Register a feature builder class.

        Args:
            builder_class: The builder class to register
        """
        if not issubclass(builder_class, BaseFeatureBuilder):
            raise TypeError(
                f"{builder_class.__name__} must inherit from BaseFeatureBuilder"
            )

        # Use the builder's name property for registration
        # We need to instantiate temporarily to get the name
        temp_instance = builder_class()
        builder_name = temp_instance.name

        if builder_name in cls._builders:
            logger.warning(f"Builder '{builder_name}' already registered, overwriting")

        cls._builders[builder_name] = builder_class
        logger.info(f"Registered feature builder: {builder_name}")

    @classmethod
    def get_builder(cls, name: str) -> Type[BaseFeatureBuilder]:
        """
        Get a builder class by name.

        Args:
            name: Name of the builder

        Returns:
            The builder class

        Raises:
            KeyError: If builder not found
        """
        if name not in cls._builders:
            raise KeyError(
                f"Builder '{name}' not found. Available: {list(cls._builders.keys())}"
            )
        return cls._builders[name]

    @classmethod
    def get_all_builders(cls) -> Dict[str, Type[BaseFeatureBuilder]]:
        """
        Get all registered builders.

        Returns:
            Dictionary mapping builder names to builder classes
        """
        return cls._builders.copy()

    @classmethod
    def list_builders(cls) -> List[str]:
        """
        Get names of all registered builders.

        Returns:
            List of builder names
        """
        return list(cls._builders.keys())

    @classmethod
    def auto_discover(cls) -> None:
        """
        Auto-discover and register all builders in the builders package.

        This scans the builders package for any classes that inherit
        from BaseFeatureBuilder and automatically registers them.
        """
        logger.info("Auto-discovering feature builders...")

        # Get the builders package path
        builders_path = Path(__file__).parent / "builders"

        if not builders_path.exists():
            logger.warning(f"Builders directory not found: {builders_path}")
            return

        # Import the builders package
        builders_package = "app.ml.features.builders"

        try:
            # Iterate through all modules in the builders package
            for finder, name, ispkg in pkgutil.iter_modules([str(builders_path)]):
                if ispkg:
                    continue  # Skip sub-packages

                module_name = f"{builders_package}.{name}"

                try:
                    # Import the module
                    module = importlib.import_module(module_name)

                    # Find all classes in the module
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)

                        # Check if it's a class and inherits from BaseFeatureBuilder
                        if (
                            inspect.isclass(attr)
                            and issubclass(attr, BaseFeatureBuilder)
                            and attr is not BaseFeatureBuilder
                        ):
                            cls.register(attr)

                except Exception as e:
                    logger.error(f"Failed to load module {module_name}: {e}")

        except Exception as e:
            logger.error(f"Failed to discover builders: {e}")

        logger.info(f"Discovery complete. Registered builders: {cls.list_builders()}")


# Auto-discover on module import
FeatureRegistry.auto_discover()
