from fastapi import APIRouter, UploadFile, File, HTTPException
from groq import Groq
import pandas as pd
import io
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("❌ Missing GROQ_API_KEY in backend/.env")

client = Groq(api_key=GROQ_API_KEY)

router = APIRouter(prefix="/api")


@router.post("/generate_story")
async def generate_story(file: UploadFile = File(...)):
    try:
        content = await file.read()
        df = pd.read_csv(io.BytesIO(content))

        prompt = f"""
You are an expert data analyst.

Create a clear, easy-to-understand story explaining the dataset.
Include trends, patterns, correlations, and insights.

Columns: {list(df.columns)}
Head of Dataset:
{df.head().to_string()}
"""

        # ----------- CALL GROQ MODEL CORRECTLY -----------
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",   # ✔ recommended free model
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
        )

        # ----------- CORRECT WAY TO READ CONTENT ----------
        story = response.choices[0].message.content

        return {"story": story}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
