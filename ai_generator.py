# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

import google.generativeai as genai
import logging
import json
import re
from faker import Faker
import random
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API Key from environment
GENAI_API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Faker for Vietnam locale
fake = Faker('vi_VN')

def setup_gemini():
    try:
        if not GENAI_API_KEY:
            logger.error("GEMINI_API_KEY not found in .env file!")
            return None
            
        genai.configure(api_key=GENAI_API_KEY)
        # Using a standard robust model
        model = genai.GenerativeModel('gemini-2.0-flash') 
        return model
    except Exception as e:
        logger.error(f"Failed to setup Gemini: {e}")
        return None

def generate_random_data(title, f_type, persona=None):
    """
    Generates random data using Faker if the title matches specific patterns.
    Persona: optional dict to override random values.
    """
    t = title.lower()
    
    # 0. Check Persona Fixed Mode
    if persona and persona.get('mode') == 'fixed':
        if re.search(r'(họ\s*và\s*tên|họ\s*tên|full\s*name|your\s*name)', t) and persona.get('name'):
            return persona['name']
        if re.search(r'(email|thư\s*điện\s*tử|mail)', t) and persona.get('email'):
            return persona['email']
        if re.search(r'(sđt|số\s*điện\s*thoại|phone|mobile|tel)', t) and persona.get('phone'):
            return persona['phone']

    # 1. Names
    if re.search(r'(họ\s*và\s*tên|họ\s*tên|full\s*name|your\s*name)', t):
        return fake.name()
    
    # 2. Email
    if re.search(r'(email|thư\s*điện\s*tử|mail)', t):
        return fake.email()
    
    # 3. Phone
    if re.search(r'(sđt|số\s*điện\s*thoại|phone|mobile|tel)', t):
        # Generate simple 10-digit number like 09xxxxxxxx to satisfy Google Form regex
        return f"09{fake.random_number(digits=8, fix_len=True)}"
    
    # 4. Address
    if re.search(r'(địa\s*chỉ|address|nơi\s*ở)', t):
        return fake.address()
        
    # 5. Date of Birth / Date
    if re.search(r'(ngày\s*sinh|dob|date\s*of\s*birth|birth|sinh\s*nhật)', t):
        # Format often requires YYYY-MM-DD for date inputs in forms
        try:
             return fake.date_of_birth(minimum_age=18, maximum_age=60).strftime('%Y-%m-%d')
        except:
             return "1995-01-01"

    # 6. Job
    if re.search(r'(nghề|chức\s*vụ|job|position|công\s*việc)', t):
        return fake.job()
        
    return None

def generate_responses(form_data, model, persona=None, imported_data=None):
    """
    Generates responses for the given form fields using Hybrid approach.
    Priority: Imported Data > Persona > AI/Faker.
    """
    if not form_data:
        return {}
        
    fields = form_data.get('fields', [])
    if not fields:
        return {}

    form_title = form_data.get('title', 'Unknown Form')
    
    answers = {}
    gemini_fields = []
    
    # Helper to match imported column to field title (Fuzzy match)
    def find_imported_value(field_title, data_row):
        if not data_row:
            return None
        # Exact match
        if field_title in data_row:
            return data_row[field_title]
        # Case insensitive
        for k, v in data_row.items():
            if str(k).lower() == field_title.lower():
                return v
        return None

    # 1. First pass: Try to fill with Import Data, Faker or logical deductions
    for field in fields:
        f_id = field['id']
        f_title = field['title']
        f_type = field.get('type', '')
        
        # 0. Check Imported Data First
        import_val = find_imported_value(f_title, imported_data)
        if import_val is not None:
             answers[f_id] = str(import_val)
             continue

        faker_val = generate_random_data(f_title, f_type, persona)
        if faker_val:
            answers[f_id] = faker_val
        else:
            gemini_fields.append(field)

    # 2. Second pass: Send remaining fields to Gemini
    # Filter out fields that already have answers
    gemini_fields = [f for f in gemini_fields if f['id'] not in answers]

    if gemini_fields and model:
        prompt_context = f"You are an AI assistant filling out a form.\n"
        prompt_context += f"Form Title: {form_title}\n"
        prompt_context += "Generate diverse, creative, and realistic answers for the following questions.\n"
        prompt_context += "Output valid JSON where keys are field IDs.\n"
        prompt_context += "Questions:\n"
        
        for field in gemini_fields:
            req_str = "(Required)" if field.get('required') else "(Optional)"
            type_str = field.get('type', 'text')
            prompt_context += f"- ID: {field['id']} [{type_str}] {req_str}\n"
            prompt_context += f"  Question: {field['title']}\n"
            if field['options']:
                prompt_context += f"  Options: {', '.join(field['options'])}\n"
            if type_str == 'checkbox':
                prompt_context += "  (Please select multiple options if applicable, return as a JSON list of strings)\n"
            if type_str == 'date':
                prompt_context += "  (Please return date in YYYY-MM-DD format)\n"
        
        prompt_context += "\nJSON Response:"
        
        try:
            response = model.generate_content(prompt_context)
            text_response = response.text
            
            if text_response.startswith('```json'):
                text_response = text_response[7:]
            if text_response.endswith('```'):
                text_response = text_response[:-3]
            
            gemini_answers = json.loads(text_response)
            
            # Validate and Clean AI Answers
            for f_id, ans in gemini_answers.items():
                # Find the corresponding field definition
                field_def = next((f for f in gemini_fields if f['id'] == f_id), None)
                if field_def and field_def['options']:
                    valid_options = field_def['options']
                    # Check if answer is valid
                    if isinstance(ans, list):
                        # Filter out invalid options
                        clean_ans = [opt for opt in ans if opt in valid_options]
                        if not clean_ans: # If all invalid, pick random
                             import random
                             clean_ans = [random.choice(valid_options)]
                        
                        answers[f_id] = clean_ans[0] 
                    else:
                        if ans not in valid_options:
                             # Try to find close match or fallback
                             if ans in valid_options:
                                 answers[f_id] = ans
                             else:
                                 # Fallback to random to prompt "400 error"
                                 import random
                                 answers[f_id] = random.choice(valid_options)
                        else:
                             answers[f_id] = ans
                else:
                    answers[f_id] = ans
            
        except Exception as e:
            logger.error(f"Error generating content: {e}")

    # 3. Final Safety Check for Required Fields
    for field in fields:
        f_id = field['id']
        is_req = field.get('required', False)
        f_type = field.get('type', 'text')
        
        if is_req and (f_id not in answers or not answers[f_id]):
            # Fallback strategy
            if field['options']:
                import random
                if f_type == 'checkbox':
                    # Select 1-2 random options
                    k = random.randint(1, min(2, len(field['options'])))
                    answers[f_id] = random.sample(field['options'], k)
                else:
                    answers[f_id] = random.choice(field['options'])
            elif f_type == 'date':
                 answers[f_id] = "1995-01-01"
            else:
                answers[f_id] = "N/A"
    
    return answers

if __name__ == "__main__":
    # Test
    model = setup_gemini()
    print("AI Generator Module Loaded")
