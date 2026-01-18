import csv
import re
import os


def parse_log_line(line):
    """Parse a single log line and extract relevant information"""
    parsed_data = {
        'Timestamp': '',
        'Sig_ID': '',
        'Message': '',
        'Classification': '',
        'Priority': '',
        'Src_IP': '',
        'Src_Port': '',
        'Dst_IP': '',
        'Dst_Port': '',
        'Protocol': '',
        'Extra': ''
    }

    # Extract timestamp
    timestamp_match = re.match(r'^(\d{2}/\d{2}-\d{2}:\d{2}:\d{2}\.\d+)', line)
    if timestamp_match:
        parsed_data['Timestamp'] = timestamp_match.group(1)

    # Extract signature ID
    sig_id_match = re.search(r'\[(\d+:\d+:\d+)\]', line)
    if sig_id_match:
        parsed_data['Sig_ID'] = sig_id_match.group(1)

    # Extract priority
    priority_match = re.search(r'\[Priority:\s*(\d+)\]', line)
    if priority_match:
        parsed_data['Priority'] = priority_match.group(1)

    # Extract protocol
    protocol_match = re.search(r'\{(\w+)\}', line)
    if protocol_match:
        parsed_data['Protocol'] = protocol_match.group(1)

    # Extract source and destination IP:Port
    ip_port_match = re.search(r'(\d+\.\d+\.\d+\.\d+):(\d+)\s*->\s*(\d+\.\d+\.\d+\.\d+):(\d+)', line)
    if ip_port_match:
        parsed_data['Src_IP'] = ip_port_match.group(1)
        parsed_data['Src_Port'] = ip_port_match.group(2)
        parsed_data['Dst_IP'] = ip_port_match.group(3)
        parsed_data['Dst_Port'] = ip_port_match.group(4)

    # Extract classification and message
    if 'BAD-TRAFFIC' in line and 'same SRC/DST' in line:
        parsed_data['Classification'] = 'Dos Attack'
        parsed_data['Message'] = 'BAD-TRAFFIC same SRC/DST'
    elif 'Custom SQL Injection Attempt Detected' in line:
        parsed_data['Classification'] = 'SQL Injection'
        parsed_data['Message'] = 'SQL Injection Attempt Detected'
    elif 'Content tampering attempt' in line:
        parsed_data['Classification'] = 'Content Tampering'
        parsed_data['Message'] = 'Content tampering attempt'

    # Extract extra information
    extra_info = []
    bracket_matches = re.findall(r'\[([^\]]+)\]', line)
    for match in bracket_matches:
        if (not re.match(r'\d+:\d+:\d+', match) and
                not match.startswith('Priority:') and
                match not in ['**', '*']):
            extra_info.append(match)

    parsed_data['Extra'] = '; '.join(extra_info)

    return parsed_data


# MODIFY THESE PATHS FOR YOUR FILES
INPUT_FILE = r"D:\studies of BIT\BIT SEM 05\Final project\Project dataset\For Honeypot\Snort\Snort.txt"
OUTPUT_FILE = r"D:\studies of BIT\BIT SEM 05\Final project\Project dataset\For Honeypot\Snort\Snort.csv"


def main():
    print("Starting log conversion...")
    print(f"Input file: {INPUT_FILE}")
    print(f"Output file: {OUTPUT_FILE}")

    # Check if input file exists
    if not os.path.exists(INPUT_FILE):
        print(f"Error: Input file does not exist: {INPUT_FILE}")
        return

    # Define CSV columns
    columns = ['Timestamp', 'Sig_ID', 'Message', 'Classification', 'Priority',
               'Src_IP', 'Src_Port', 'Dst_IP', 'Dst_Port', 'Protocol', 'Extra']

    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as infile:
            with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=columns)
                writer.writeheader()

                line_count = 0
                processed_count = 0

                for line in infile:
                    line = line.strip()
                    line_count += 1

                    if line:  # Skip empty lines
                        parsed_data = parse_log_line(line)
                        writer.writerow(parsed_data)
                        processed_count += 1

                        # Show progress every 100 lines
                        if line_count % 100 == 0:
                            print(f"Processed {line_count} lines...")

                print(f"\n✅ Conversion completed successfully!")
                print(f"Total lines read: {line_count}")
                print(f"Lines written to CSV: {processed_count}")
                print(f"Output saved to: {OUTPUT_FILE}")

    except Exception as e:
        print(f"❌ Error during conversion: {str(e)}")


if __name__ == "__main__":
    main()