import os

def find_sql_params():
    target_dir = r"c:\Users\USER\OneDrive\Desktop\Study_Stuff\TY Sem 6\MIS\Lcemi_Project"
    for root, dirs, files in os.walk(target_dir):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file)
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                if "%s" in content:
                    print(f"Found %s in {file}")

if __name__ == "__main__":
    find_sql_params()
