#/bin/bash
DATABASE_NAME="dblp"

python3 from_egsm_to_vf.py \
    --src_folder_path="/home/frosa/dataset/EGSM_GRAPHS/${DATABASE_NAME}" \
    --dest_folder_path="/home/frosa/dataset/EGSM_GRAPHS/${DATABASE_NAME}/VF_format"

