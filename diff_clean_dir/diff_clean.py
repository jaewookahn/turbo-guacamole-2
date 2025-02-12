import os
import hashlib
import logging
import argparse
from tqdm import tqdm

# Parse command-line arguments
parser = argparse.ArgumentParser(description="Compare files in two directories and delete identical ones in the first directory.")
parser.add_argument("dir_a", help="Path to the first directory")
parser.add_argument("dir_b", help="Path to the second directory")
parser.add_argument("log_file", help="Path to the log file")
parser.add_argument("--no-dryrun", action="store_true", help="Disable dry-run mode (actually delete files)")
args = parser.parse_args()

# Configure logging
logging.basicConfig(filename=args.log_file, level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
print(f'Logging to {args.log_file}')

def md5sum(file_path):
    """Calculate the MD5 checksum of a file."""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def compare_and_delete(dir_a, dir_b, dryrun=True):
    msg = f'dryrun: {dryrun} {dir_a} {dir_b}'
    print(msg)
    logging.info(msg)
    """Compare files in dir_a with corresponding files in dir_b and delete if identical."""
    all_files = []
    deleted_count = 0
    for root, _, files in os.walk(dir_a):
        for file in files:
            all_files.append(os.path.join(root, file))
    
    with tqdm(total=len(all_files), desc="Processing files", unit="file") as pbar:
        for file_a in all_files:
            if file_a.endswith('.DS_Store'):
                continue
            rel_path = os.path.relpath(file_a, dir_a)
            file_b = os.path.join(dir_b, rel_path)

            if os.path.exists(file_b) and os.path.isfile(file_b):
                src_md5sum = md5sum(file_a)
                if src_md5sum == md5sum(file_b):
                    logging.info(f"Identical file found: {file_a} src_md5sum:{src_md5sum}")
                    logging.info(f"Deleting identical file: {file_a}")
                    if not dryrun:
                        os.remove(file_a)
                        deleted_count += 1
                else:
                    logging.error(f"Checksum error: {file_a} {file_b}")
            else:
                logging.error(f"File not exist {file_b}")

            pbar.set_postfix(deleted=deleted_count)
            pbar.update(1)

if __name__ == "__main__":
    compare_and_delete(args.dir_a, args.dir_b, not args.no_dryrun)
