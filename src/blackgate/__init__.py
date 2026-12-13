"""Blackgate: an open-source evaluation harness for coding agents."""

from importlib.metadata import version

# Read the version from the installed package metadata, so pyproject.toml is the only
# place the version number is written down.
__version__ = version("blackgate-harness")

__all__ = ["__version__"]
