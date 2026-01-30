import requests
import os
import sys

def download_file(url, filename):
    response = requests.get(url, stream=True)
    response.raise_for_status()
    with open(filename, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"Downloaded {filename}")

def main():
    record_id = "8175939"
    api_url = f"https://zenodo.org/api/records/{record_id}"
    
    print(f"Fetching record metadata from {api_url}")
    response = requests.get(api_url)
    response.raise_for_status()
    data = response.json()
    
    files = data.get('files', [])
    if not files:
        print("No files found in record.")
        sys.exit(1)
        
    # Look for the main data file. 
    # Usually it's a csv or csv.gz
    # Let's list them to be sure or pick the largest one.
    
    print("Files found:")
    for f in files:
        print(f"- {f['key']} ({f['size']} bytes)")

    # The dataset title is "LOTUS Natural Products Database (Supplemented)"
    # We want the file that contains the data.
    # We will prioritize files ending in .csv.gz or .csv
    
    target_file = None
    
    # Heuristic: Pick the largest file that ends with csv.gz or csv
    candidates = [f for f in files if f['key'].endswith('.csv.gz') or f['key'].endswith('.csv') or f['key'].endswith('.tsv.gz')]
    
    if candidates:
        target_file = max(candidates, key=lambda x: x['size'])
    else:
        # Fallback to largest file overall
        target_file = max(files, key=lambda x: x['size'])
        
    print(f"Selected file: {target_file['key']}")
    
    download_url = target_file['links']['self']
    dest_path = os.path.join("download", target_file['key'])
    
    download_file(download_url, dest_path)

if __name__ == "__main__":
    main()
