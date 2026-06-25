import pandas as pd


def cleaning_suggestions(df: pd.DataFrame) -> list[str]:
    suggestions = []
    missing = df.isna().sum()
    for col, count in missing[missing > 0].items():
        suggestions.append(f"Fill or review {count} missing values in '{col}'.")
    duplicates = int(df.duplicated().sum())
    if duplicates:
        suggestions.append(f"Remove {duplicates} duplicate rows.")
    if not suggestions:
        suggestions.append("No obvious cleaning issues detected.")
    return suggestions


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    cleaned = df.copy()
    before = {"missing_values": int(cleaned.isna().sum().sum()), "duplicate_rows": int(cleaned.duplicated().sum())}
    cleaned = cleaned.drop_duplicates()
    for col in cleaned.columns:
        if cleaned[col].isna().any():
            if pd.api.types.is_numeric_dtype(cleaned[col]):
                cleaned[col] = cleaned[col].fillna(cleaned[col].median())
            else:
                mode = cleaned[col].mode()
                cleaned[col] = cleaned[col].fillna(mode.iloc[0] if not mode.empty else "Unknown")
    after = {"missing_values": int(cleaned.isna().sum().sum()), "duplicate_rows": int(cleaned.duplicated().sum())}
    return cleaned, {"before": before, "after": after}
