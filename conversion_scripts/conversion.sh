#/bin/bash
DATABASE_NAME="DBLP"

python3 from_vf_to_egsm.py \
    --src_folder_path="/dataset/${DATABASE_NAME}" \
    --graph_path="" \
    --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format"

for qs in 64 32 16 8; do
    echo "Converting query set ${qs}"
    python3 from_vf_to_egsm.py \
        --src_folder_path="/dataset/${DATABASE_NAME}" \
        --graph_path="${qs}/node_induced/original_labels" \
        --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format"

    python3 from_vf_to_egsm.py \
        --src_folder_path="/dataset/${DATABASE_NAME}" \
        --graph_path="${qs}/node_induced/label_64" \
        --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format"

    python3 from_vf_to_egsm.py \
        --src_folder_path="/dataset/${DATABASE_NAME}" \
        --graph_path="${qs}/node_induced/label_32" \
        --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format"

    python3 from_vf_to_egsm.py \
        --src_folder_path="/dataset/${DATABASE_NAME}" \
        --graph_path="${qs}/node_induced/label_16" \
        --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format"

    python3 from_vf_to_egsm.py \
        --src_folder_path="/dataset/${DATABASE_NAME}" \
        --graph_path="${qs}/node_induced/label_8" \
        --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format" 
    
    python3 from_vf_to_egsm.py \
        --src_folder_path="/dataset/${DATABASE_NAME}" \
        --graph_path="${qs}/node_induced/label_4" \
        --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format"

    python3 from_vf_to_egsm.py \
        --src_folder_path="/dataset/${DATABASE_NAME}" \
        --graph_path="${qs}/node_induced/label_2" \
        --dest_folder_path="/dataset/${DATABASE_NAME}/EGSM_format"
done

