"""
Filtering utilities for API queries.
"""

from typing import Any

from sqlalchemy import and_
from sqlalchemy.orm import Query

from src.app.core.logging import get_logger

logger = get_logger(__name__)


class FilterOperator:
    """Filter operators for query building."""

    EQ = "eq"  # Equal
    NE = "ne"  # Not equal
    GT = "gt"  # Greater than
    GTE = "gte"  # Greater than or equal
    LT = "lt"  # Less than
    LTE = "lte"  # Less than or equal
    LIKE = "like"  # Like (SQL pattern)
    ILIKE = "ilike"  # Case-insensitive like
    IN = "in"  # In list
    NOT_IN = "not_in"  # Not in list


class FilterField:
    """Filter field definition."""

    def __init__(
        self,
        name: str,
        operator: str = FilterOperator.EQ,
        value: Any | None = None,
    ):
        self.name = name
        self.operator = operator
        self.value = value


def apply_filters(query: Query[Any], filters: dict[str, Any]) -> Query[Any]:
    """Apply filters to SQLAlchemy query."""
    try:
        if not filters:
            return query

        filter_conditions = []

        for field_name, filter_value in filters.items():
            if filter_value is None:
                continue

            # Handle different filter formats
            if isinstance(filter_value, dict):
                # Format: {"field": {"operator": "value"}}
                for operator, value in filter_value.items():
                    condition = build_filter_condition(field_name, operator, value)
                    if condition is not None:
                        filter_conditions.append(condition)
            else:
                # Format: {"field": "value"} (default to EQ)
                condition = build_filter_condition(field_name, FilterOperator.EQ, filter_value)
                if condition is not None:
                    filter_conditions.append(condition)

        if filter_conditions:
            query = query.filter(and_(*filter_conditions))

        return query
    except Exception as e:
        logger.error(f"Error applying filters: {e}")
        return query


def build_filter_condition(column: Any, operator: str, value: Any) -> Any:
    """Build a single filter condition from a SQLAlchemy column attribute.

    Args:
        column: The SQLAlchemy model column (InstrumentedAttribute), not a string.
        operator: Filter operator string (e.g. "eq", "like").
        value: The value to filter by.

    Returns:
        A SQLAlchemy filter expression, or None if operator is unknown.

    Note: Previous code passed a field *name* (str) here and called string
    methods like .like()/.ilike()/.in_()/.notin_() which do not exist on str.
    The parameter is now typed as InstrumentedAttribute so callers must pass
    the actual column object.
    """
    try:
        if operator == FilterOperator.EQ:
            return column == value
        elif operator == FilterOperator.NE:
            return column != value
        elif operator == FilterOperator.GT:
            return column > value
        elif operator == FilterOperator.GTE:
            return column >= value
        elif operator == FilterOperator.LT:
            return column < value
        elif operator == FilterOperator.LTE:
            return column <= value
        elif operator == FilterOperator.LIKE:
            return column.like(f"%{value}%")
        elif operator == FilterOperator.ILIKE:
            return column.ilike(f"%{value}%")
        elif operator == FilterOperator.IN:
            return column.in_(value)
        elif operator == FilterOperator.NOT_IN:
            return column.notin_(value)
        else:
            logger.warning(f"Unknown filter operator: {operator}")
            return None
    except Exception as e:
        logger.error(f"Error building filter condition: {e}")
        return None


def parse_filter_string(filter_string: str) -> dict[str, Any]:
    """Parse filter string from query parameters."""
    """Example: "name:John,age:gt:25,active:eq:true" """
    try:
        filters: dict[str, Any] = {}

        if not filter_string:
            return filters

        for filter_part in filter_string.split(","):
            if ":" not in filter_part:
                continue

            parts = filter_part.split(":")

            if len(parts) == 2:
                # Simple format: field:value
                field, value = parts
                filters[field] = value
            elif len(parts) == 3:
                # Operator format: field:operator:value
                field, operator, value = parts
                if field not in filters:
                    filters[field] = {}
                filters[field][operator] = value

        return filters
    except Exception as e:
        logger.error(f"Error parsing filter string: {e}")
        return {}
