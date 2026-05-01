import subprocess
import sys

def main():
    # Call the main script in the code/ directory
    try:
        subprocess.run([sys.executable, "code/main.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running agent: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
