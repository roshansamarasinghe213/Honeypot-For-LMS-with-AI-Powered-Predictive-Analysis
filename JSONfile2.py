import json
import re
import os
import sys


def parse_ssh_logs_to_json(input_file_path, output_file_path=None):
    """
    Parse SSH honeypot logs from a text file and convert to JSON format.

    Args:
        input_file_path (str): Path to the input text file containing logs
        output_file_path (str, optional): Path for the output JSON file.
                                        If None, uses input filename with .json extension
    """

    # Check if input file exists
    if not os.path.exists(input_file_path):
        print(f"Error: File '{input_file_path}' not found.")
        return False

    # Set default output path if not provided
    if output_file_path is None:
        base_name = os.path.splitext(os.path.basename(input_file_path))[0]
        output_file_path = f"{base_name}_converted.json"

    try:
        # Read the log file
        with open(input_file_path, 'r', encoding='utf-8') as f:
            log_content = f.read()

        log_entries = []

        # Multiple regex patterns to handle different types of Cowrie log entries

        # Pattern 1: New connection logs
        connection_pattern = re.compile(
            r"^(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z)\s"
            r"\[cowrie\.ssh\.factory\.CowrieSSHFactory\]\s"
            r"New connection:\s(?P<source_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(?P<source_port>\d+)\s"
            r"\((?P<target_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(?P<target_port>\d+)\)\s"
            r"\[session:\s(?P<session_id>[a-f0-9]+)\]$"
        )

        # Pattern 2: Login attempt logs
        login_pattern = re.compile(
            r"^(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z)\s"
            r"\[HoneyPotSSHTransport,\d+,(?P<source_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\]\s"
            r"login attempt\s\[b'(?P<username>[^']+)'/b'(?P<password>[^']*)'\]\s"
            r"(?P<result>succeeded|failed)$"
        )

        # Pattern 3: SSH version logs
        ssh_version_pattern = re.compile(
            r"^(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z)\s"
            r"\[HoneyPotSSHTransport,\d+,(?P<source_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\]\s"
            r"Remote SSH version:\s(?P<ssh_version>.+)$"
        )

        # Pattern 4: Connection lost logs
        connection_lost_pattern = re.compile(
            r"^(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z)\s"
            r"\[HoneyPotSSHTransport,\d+,(?P<source_ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\]\s"
            r"Connection lost after\s(?P<duration>[\d.]+)\sseconds$"
        )

        patterns = [
            ('new_connection', connection_pattern),
            ('login_attempt', login_pattern),
            ('ssh_version', ssh_version_pattern),
            ('connection_lost', connection_lost_pattern)
        ]

        # Process each line
        lines_processed = 0
        lines_matched = 0

        for line in log_content.strip().split('\n'):
            line = line.strip()
            if line:  # Skip empty lines
                lines_processed += 1
                matched = False

                # Try each pattern
                for event_type, pattern in patterns:
                    match = pattern.match(line)
                    if match:
                        log_entry = match.groupdict()
                        log_entry['event_type'] = event_type  # Add event type to the entry
                        log_entries.append(log_entry)
                        lines_matched += 1
                        matched = True
                        break

                if not matched:
                    # Only show warnings for lines that look like they might be important
                    if any(keyword in line for keyword in ['login', 'connection', 'password', 'ssh', 'attempt']):
                        print(f"Warning: Could not parse line: {line}")
                    # Silently skip system startup messages and debug logs

        # Convert to JSON
        json_output = json.dumps(log_entries, indent=4, ensure_ascii=False)

        # Write to output file
        with open(output_file_path, 'w', encoding='utf-8') as f:
            f.write(json_output)

        print(f"Successfully processed {lines_processed} lines")
        print(f"Successfully parsed {lines_matched} log entries")
        print(f"JSON data has been saved to '{output_file_path}'")
        return True

    except FileNotFoundError:
        print(f"Error: Could not find file '{input_file_path}'")
        return False
    except PermissionError:
        print(f"Error: Permission denied when trying to read '{input_file_path}' or write to '{output_file_path}'")
        return False
    except Exception as e:
        print(f"Error: An unexpected error occurred: {str(e)}")
        return False


def main():
    """
    Main function to handle command line arguments or interactive input
    """
    if len(sys.argv) > 1:
        # Use command line argument
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        # Interactive input - you can either prompt for input or hardcode the paths
        # Option 1: Hardcode your specific paths
        input_file = r"D:\studies of BIT\BIT SEM 05\Final project\Project dataset\For Honeypot\Cowrie\cowrieNormal_8_11.txt"
        output_file = "2025-8-11.json"

        # Option 2: Uncomment below lines if you want interactive input instead
        # input_file = input("Enter the path to your log file: ").strip()
        # output_file = input("Enter output JSON file path (press Enter for default): ").strip()
        # if not output_file:
        #     output_file = None

    # Remove quotes if user added them around the path
    input_file = input_file.strip('"\'')
    if output_file:
        output_file = output_file.strip('"\'')

    success = parse_ssh_logs_to_json(input_file, output_file)

    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()