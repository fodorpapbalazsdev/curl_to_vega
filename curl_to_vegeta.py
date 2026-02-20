import argparse
import re
import sys
from pathlib import Path

def parse_curl_command(curl_str):
    """
    Parses a cURL command string and extracts the method, URL, headers, and data.
    Returns a dictionary with these components.
    """
    # Normalize the string: remove line continuations and extra spaces
    curl_str = re.sub(r'\\\s*\n\s*', ' ', curl_str).strip()
    
    # Basic validation
    if not curl_str.startswith('curl'):
        raise ValueError("The input does not appear to be a curl command.")
    
    # Initialize parsed components
    parsed = {
        'method': 'GET',  # Default method
        'url': None,
        'headers': {},
        'data': None
    }
    
    # Tokenize the command, handling quoted arguments
    tokens = []
    # This regex matches tokens: either quoted strings or non-space sequences
    token_pattern = re.compile(r'''("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\S+)\s*''')
    for match in token_pattern.finditer(curl_str):
        token = match.group(1).strip()
        # Remove surrounding quotes if present
        if (token.startswith('"') and token.endswith('"')) or (token.startswith("'") and token.endswith("'")):
            token = token[1:-1]
        tokens.append(token)
    
    # Remove the initial 'curl' command
    if tokens and tokens[0] == 'curl':
        tokens = tokens[1:]
    
    # Parse the tokens
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token in ('-X', '--request'):
            # Next token is the HTTP method
            if i + 1 < len(tokens):
                parsed['method'] = tokens[i+1].upper()
                i += 2
            else:
                raise ValueError(f"Option {token} requires an argument.")
        elif token in ('-H', '--header'):
            # Next token is a header string "Key: Value"
            if i + 1 < len(tokens):
                header_str = tokens[i+1]
                if ':' in header_str:
                    key, value = header_str.split(':', 1)
                    parsed['headers'][key.strip()] = value.strip()
                i += 2
            else:
                raise ValueError(f"Option {token} requires an argument.")
        elif token in ('-d', '--data', '--data-raw', '--data-ascii', '--data-binary'):
            # Next token is the request body data
            if i + 1 < len(tokens):
                parsed['data'] = tokens[i+1]
                # If a data body is provided, default method becomes POST if not set explicitly
                if parsed['method'] == 'GET':
                    parsed['method'] = 'POST'
                i += 2
            else:
                raise ValueError(f"Option {token} requires an argument.")
        elif token == '--url':
            # Next token is the URL
            if i + 1 < len(tokens):
                parsed['url'] = tokens[i+1]
                i += 2
            else:
                raise ValueError(f"Option {token} requires an argument.")
        elif token.startswith('http://') or token.startswith('https://'):
            # This is likely the URL
            parsed['url'] = token
            i += 1
        else:
            # Ignore other curl flags (like -s, -i, etc.) for now
            i += 1
    
    if not parsed['url']:
        # If no URL was found with a flag, the first non-flag token might be the URL
        for token in tokens:
            if token.startswith('http'):
                parsed['url'] = token
                break
    
    if not parsed['url']:
        raise ValueError("Could not find a URL in the curl command.")
    
    return parsed

def write_vegeta_target(parsed_data, output_file):
    """
    Writes the parsed cURL data to a file in Vegeta target format.
    """
    with open(output_file, 'w') as f:
        # Write the request line: METHOD URL
        f.write(f"{parsed_data['method']} {parsed_data['url']}\n")
        
        # Write all headers
        for key, value in parsed_data['headers'].items():
            f.write(f"{key}: {value}\n")
        
        # If there is a data body, write a blank line and then the data
        if parsed_data['data']:
            f.write("\n")
            f.write(f"{parsed_data['data']}\n")

def main():
    parser = argparse.ArgumentParser(description='Convert a cURL command to a Vegeta targets file.')
    parser.add_argument('input_file', nargs='?', default='request.txt', help='Input file containing the curl command (default: request.txt)')
    parser.add_argument('output_file', nargs='?', default='targets.txt', help='Output file for Vegeta (default: targets.txt)')
    args = parser.parse_args()
    
    input_path = Path(args.input_file)
    if not input_path.is_file():
        print(f"Error: Input file '{args.input_file}' not found.", file=sys.stderr)
        sys.exit(1)
    
    # Read the entire content of the input file
    curl_content = input_path.read_text().strip()
    
    try:
        parsed = parse_curl_command(curl_content)
        write_vegeta_target(parsed, args.output_file)
        print(f"Successfully converted '{args.input_file}' to '{args.output_file}'.")
        print(f"Method: {parsed['method']}")
        print(f"URL: {parsed['url']}")
        print(f"Headers: {len(parsed['headers'])} found.")
        if parsed['data']:
            print(f"Data: {len(parsed['data'])} characters.")
    except Exception as e:
        print(f"Error parsing the curl command: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
