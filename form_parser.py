import re
import json
# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

import requests

from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_form_data(url):
    """
    Parses a Google Form URL and extracts the title, description, and form fields.
    Returns:
        dict: A dictionary containing 'title', 'description', 'form_id', and 'fields'.
              'fields' is a list of dicts with 'id', 'title', 'type', and 'options' (if applicable).
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')

        # 1. Extract FB_PUBLIC_LOAD_DATA_
        # This is the raw JSON data that populates the form
        script_data = None
        for script in soup.find_all('script'):
            if 'FB_PUBLIC_LOAD_DATA_' in script.text:
                script_data = script.text
                break
        
        if not script_data:
            logger.error("Could not find FB_PUBLIC_LOAD_DATA_ in the page.")
            return None

        # Clean up the script content to get just the JSON
        # Usually looks like: var FB_PUBLIC_LOAD_DATA_ = [ ... ];
        match = re.search(r'var FB_PUBLIC_LOAD_DATA_ = (\[.*?\]);\s*$', script_data, re.DOTALL | re.MULTILINE)
        if not match:
             # Try simpler extraction if regex fails due to whitespace
            start = script_data.find('[')
            end = script_data.rfind(']') + 1
            if start != -1 and end != -1:
                json_str = script_data[start:end]
            else:
                logger.error("Could not extract JSON from script variable.")
                return None
        else:
            json_str = match.group(1)

        data = json.loads(json_str)

        # 2. Extract Basic Info
        # Structure of data (heuristic based on common Google Forms):
        # data[1][1] -> Form Title
        # data[1][0] -> Form Description
        # data[1][8] -> Title (sometimes)
        # data[14] -> Field data? No, it's usually data[1][1] for questions.
        
        # New Google Forms structure (approximate)
        # data[0] is usually null
        # data[1] contains form metadata
        # data[1][1] is Questions List
        
        form_title = data[3] if len(data) > 3 else "Untitled Form"
        # Sometimes description is not easily found in top level, checking data[1][0]
        # Let's fallback to soup title if needed
        if not form_title:
             form_title = soup.title.string

        # data[1][1] seems to be the main list of questions in many versions
        # Let's try to find the list of questions. 
        # It's often a list of lists.
        
        # Searching for the structure that looks like a question list
        # We look for entry IDs which are huge integers e.g. 123456789
        
        parsed_fields = []
        
        # The structure is messy. Let's hunt for the list that contains items with IDs.
        # usually data[1][1]
        
        raw_questions = []
        try:
             raw_questions = data[1][1]
        except (IndexError, TypeError):
             logger.warning("Could not find standard question list at data[1][1].")

        if not raw_questions:
             # Fallback or different version
             pass

        for item in raw_questions:
            # item structure: [id, title, description, type??, [[option1, ...], ...]]
            # checking if it looks like a question
            if not isinstance(item, list) or len(item) < 2:
                continue
            
            # entry ID is usually nested deeper. 
            # item[0] is NOT the entry ID usually. 
            # item[4] usually contains the validation/entry ID info.
            # item[4][0][0] -> is the entry ID (e.g., 208638360)
            
            question_title = item[1]
            question_id = None
            
            try:
                # The entry ID used for submission (entry.12345) is hidden here
                question_id = item[4][0][0]
            except (IndexError, TypeError):
                # Maybe it's a section header or image, skip if no ID
                continue

            # Skip if no valid ID
            if not question_id:
                continue

            # Determine type and options
            options = []
            q_type = "text" # default
            is_required = False
            raw_type = item[3]

            if raw_type == 0: q_type = "text"
            elif raw_type == 1: q_type = "paragraph"
            elif raw_type == 2: q_type = "radio"
            elif raw_type == 3: q_type = "dropdown" # behaves like radio
            elif raw_type == 4: q_type = "checkbox"
            elif raw_type == 5: q_type = "scale"
            elif raw_type == 9: q_type = "date"
            elif raw_type == 10: q_type = "time"

            try:
                # item[4][0][2] is usually "1" if required
                if len(item[4][0]) > 2 and item[4][0][2] == 1:
                    is_required = True
            except:
                pass
            
            try:
                # item[4][0][1] is an array of options [[value, ...], ...]
                raw_options = item[4][0][1]
                if raw_options:
                    options = [opt[0] for opt in raw_options if opt[0]]
            except (IndexError, TypeError):
                pass
            
            parsed_fields.append({
                "id": str(question_id),
                "title": question_title,
                "type": q_type,
                "options": options,
                "required": is_required,
                "debug_type": raw_type
            })

        # Also get the form action URL
        if '/viewform' in url:
            action_url = url.replace('/viewform', '/formResponse')
        elif '/d/' in url:
             action_url = url.rstrip('/') + '/formResponse'
        else:
             action_url = url

        # 3. Hidden Fields
        hidden_fields = {}
        for input_tag in soup.find_all('input', {'type': 'hidden'}):
            name = input_tag.get('name')
            value = input_tag.get('value')
            if name and value:
                hidden_fields[name] = value

        # 4. Calculate pageHistory for multi-page forms
        # Count only standard section breaks (Type 8)
        # Note: The main page is 0. Each section add 1.
        page_ids = [0]
        current_page = 0
        
        for item in raw_questions:
             # Check if item is a section header (Type 8)
             # Structure: [id, title, desc, type, ...]
             if len(item) > 3 and item[3] == 8:
                 current_page += 1
                 page_ids.append(current_page)
        
        # Construct pageHistory string "0,1,2"
        # Only override if we found multiple pages
        if len(page_ids) > 1:
            hidden_fields['pageHistory'] = ",".join(map(str, page_ids))
            logger.info(f"Detected multi-page form. Sections: {len(page_ids)}. pageHistory set to: {hidden_fields['pageHistory']}")

        return {
            "title": form_title,
            "action_url": action_url,
            "fields": parsed_fields,
            "hidden_fields": hidden_fields
        }

    except Exception as e:
        logger.error(f"Error parsing form: {e}")
        return None

if __name__ == "__main__":
    # Test with the user provided URL
    test_url = "https://docs.google.com/forms/d/e/1FAIpQLScT_5NyvlFuli9gQuQ3SnpTYPJLYUdI2oCHAVtWOtCsJt5XBw/viewform?usp=header"
    print(json.dumps(get_form_data(test_url), indent=2, ensure_ascii=False))
