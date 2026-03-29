import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
import argparse
from call_function import available_functions,call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("key no work")
    
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        generated_content = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt),
        )
        if get_generated_content(generated_content,args,messages) == 0:
            return
        
    print("20 > respondes")
    sys.exit(1)

def get_generated_content(generated_content,args,messages):
    
    candidates = generated_content.candidates
    
    if candidates:
        for candidate in candidates:
            messages.append(candidate.content)
    
    usage = generated_content.usage_metadata
    
    if usage is None:
        raise RuntimeError("usage is nonetype")
    
    else:
        prompt_tokens = usage.prompt_token_count
        response_tokens =  usage.candidates_token_count
        
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")
        
    calls = generated_content.function_calls
    function_responses = []
    
    if calls:
        for call in calls:
            function_call_result = call_function(call, args.verbose)
            
            if function_call_result.parts is None:
                raise Exception(f"ERROR: no called function parts")
            
            partszero = function_call_result.parts[0]
            function_response=partszero.function_response
            
            if function_response is None:
                raise Exception(f"ERROR: no function response")
            
            if function_response.response is None:
                raise Exception(f"ERROR: no response")
            
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            
            function_responses.append(partszero)
    else:
        print(f"Response:")
        print(f"{generated_content.text}")
        return 0
    
    if function_responses:
        messages.append(types.Content(role="user", parts=function_responses))

if __name__ == "__main__":
    main()
