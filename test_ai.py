from ai_generator import setup_gemini, generate_responses

def test_ai():
    print("Testing AI Key...")
    model = setup_gemini()
    if not model:
        print("FAILED to setup mode.")
        return

    test_data = {
        "title": "Test Survey",
        "fields": [
            {"id": "111", "title": "Who is the president of US?", "type": "text", "options": []}
        ]
    }
    
    print("Generating response...")
    res = generate_responses(test_data, model)
    print("AI Response:", res)

if __name__ == "__main__":
    test_ai()
