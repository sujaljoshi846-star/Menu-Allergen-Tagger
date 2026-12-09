
# Menu Allergen Tagger

## 1. Project Overview
Menu Allergen Tagger is a Python-based rule-driven system
that identifies food categories and potential allergens
from restaurant menu descriptions.

## 2. Problem Statement
The system processes 300 dishes from 8 restaurants
and identifies:
- Vegetarian
- Egg
- Non-Vegetarian
- Nuts
- Dairy
- Gluten

Uncertain dishes are sent for human review.

## 3. Technologies Used
- Python
- Pandas
- NumPy
- Jupyter Notebook
- Rule-Based Classification

## 4. Project Workflow
1. Load restaurant menu dataset.
2. Clean missing descriptions.
3. Combine dish names and descriptions.
4. Apply keyword-based diet classification.
5. Detect potential allergens.
6. Send uncertain dishes for human review.
7. Generate tags.csv and review.csv.

## 5. Output Files
- menu.csv: Input dataset.
- tags.csv: Final tagging results.
- review.csv: Human review list.
- human_review_template.csv: Human verification template.

## 6. Safety Approach
The system does not assume that an allergen is absent
just because its keyword is missing from the description.
Uncertain information is flagged for human verification.

## 7. Current Results
- Total dishes processed: 300
- Diet classification uses rule-based keywords.
- Uncertain dishes are flagged for human review.

## 8. Limitations
This is a rule-based prototype, not a trained machine
learning model. Ingredient descriptions may be incomplete.
Human verification is required before confirming allergen absence.

## 9. Design Note: Scaling to 50,000 Dishes per Week
1. Use batch processing to ingest new menu data.
2. Use scalable workers to process multiple dishes in parallel.
3. Maintain a central ingredient and allergen dictionary.
4. Send uncertain dishes to a human review queue.
5. Track false negatives and audit verified ingredient data.
6. Version classification rules and monitor performance regularly.
