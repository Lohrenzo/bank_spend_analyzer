"""
Uses OpenAI to convert raw statement text into structured transactions
"""

import json
import pandas as pd
from openai import OpenAI
from config import OPENAI_MODEL


class TransactionParser:
    def __init__(self, raw_text: str):
        self.raw_text = raw_text
        self.client = OpenAI()

        self.payload: dict | None = None
        self.df: pd.DataFrame | None = None
        self.opening_balance: float | None = None
        self.closing_balance: float | None = None

    SYSTEM_PROMPT = """
    You extract bank transactions.

    Return ONLY a JSON object with this EXACT structure:

    {
      "transactions": [
        {
          "date": "YYYY-MM-DD",
          "description": "string",
          "amount": number,
          "balance": number,
          "category": "Food | Rent | Transport | Shopping | Utilities | Subscriptions | Income | Savings | Investments | Credit Card Payments | Other"
        }
      ],
      "opening_balance": number,
      "closing_balance": number
    }

    Rules:
    - Use key name EXACTLY as defined
    - Do not add extra fields
    - Do not include explanations
    """

    def parse(self) -> pd.DataFrame:
        """Runs the LLM parsing once and stores everything."""
        response = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": self.raw_text},
            ],
        )

        content = response.choices[0].message.content
        if not content.strip():
            raise ValueError("No content returned from LLM")

        self.payload = json.loads(content)

        self._extract_transactions()
        self._extract_balances()

        return self.df

    def _extract_transactions(self):
        if "transactions" not in self.payload:
            raise ValueError("Missing 'transactions' key")

        self.df = pd.DataFrame(self.payload["transactions"])

        required_cols = {
            "date",
            "description",
            "amount",
            "category",
            "balance",
        }
        missing = required_cols - set(self.df.columns)

        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        self.df["date"] = pd.to_datetime(self.df["date"])

    def _extract_balances(self):
        if "opening_balance" in self.payload:
            self.opening_balance = float(self.payload["opening_balance"])
        else:
            # Fallback: infer from first transaction
            first = self.df.iloc[0]
            self.opening_balance = float(first["balance"] - first["amount"])

        if "closing_balance" in self.payload:
            self.closing_balance = float(self.payload["closing_balance"])
        else:
            self.closing_balance = float(self.df.iloc[-1]["balance"])


# SYSTEM_PROMPT = """
# You extract bank transactions.

# Return ONLY a JSON object with this EXACT structure:

# {
#   "transactions": [
#     {
#       "date": "YYYY-MM-DD",
#       "description": "string",
#       "amount": number,
#       "balance": number,
#       "category": "Food | Rent | Transport | Shopping | Utilities | Subscriptions | Income | Savings | Investments | Credit Card Payments | Other"
#     }
#   ],
#   "opening_balance": number,
#   "closing_balance": number
# }

# Rules:
# - Use key name EXACTLY "category"
# - Use key name EXACTLY "date"
# - Use key name EXACTLY "description"
# - Use key name EXACTLY "amount"
# - Use key name EXACTLY "balance"
# - Use key name EXACTLY "opening_balance"
# - Use key name EXACTLY "closing_balance"
# - Do not rename fields
# - Do not add extra fields
# - Do not include explanations
# - Categorize each transaction into:
#   Food, Rent, Transport, Shopping, Utilities, Subscriptions, Income, Savings, Investments, Credit Card Payments, Other
# - Get the opening balance from the balance summary at the beginning of the statement where it says opening balance or starting balance or just analyze the first transaction to get the balance. Bear in mind that the balance of the first transaction would most likely be the balance plus the amount of the transaction.
# - Get the closing balance from the balance summary at the end of the statement or just analyze the last transaction to get the balance
# """
