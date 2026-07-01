import os
import subprocess

base_dir = "tigress_scripts"
c_folder = os.path.join(base_dir, "base_algorithms")
c_files = [f for f in os.listdir(c_folder) if f.endswith(".c")]

sh_files = [f for f in os.listdir(base_dir) if f.endswith(".sh")]

for c_file in c_files:
    for sh_file in sh_files:
        c_path = os.path.join(c_folder, c_file)
        sh_path = os.path.join(base_dir, sh_file)
        print("\n\n\n\n================================================\nUsing obfuscation technique:", sh_file)

        subprocess.run([sh_path, c_path, "10"])