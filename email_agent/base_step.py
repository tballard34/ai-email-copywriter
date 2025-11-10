"""
Abstract base class for pipeline steps.

This module defines the BaseStep abstract class that all pipeline steps should inherit from.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any


class BaseStep(ABC):
    """
    Abstract base class for pipeline steps.
    
    All pipeline steps should inherit from this class and implement the execute method.
    """
    
    @abstractmethod
    def execute(self, input_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute the pipeline step.
        
        Args:
            input_data: Optional input data for the step.
            
        Returns:
            Dict[str, Any]: Dictionary containing at minimum:
                - "output_csv": Path to the output CSV file
                - "processed_count": Number of items processed
        """
        pass 