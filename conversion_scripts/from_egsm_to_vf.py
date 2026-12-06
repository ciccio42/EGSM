import argparse
import glob
import os
from collections import OrderedDict


def convert(src_file_path, dest_file_path):

    # open file
    with open(src_file_path) as f:

        # read lines
        lines = f.readlines()

        num_nodes = 0
        # num_edges = 0
        nodes_dict = OrderedDict()
        edges_dict = OrderedDict()
        node_degree = OrderedDict()
        num_edges = 0
        
        for line_indx, line in enumerate(lines):
            if 't' in line:
                num_nodes = int(line.split(' ')[-2])
                num_edges = int(line.split(' ')[-1])
            if 'v' in line:
                node_id = int(line.split(' ')[1])
                node_label = int(line.split(' ')[2])
                nodes_dict[node_id] = node_label
                node_degree[node_id] =  int(line.split(' ')[3])
                
            if 'e' in line:
                src = int(line.split(' ')[1])
                dest = int(line.split(' ')[2])
                if src not in edges_dict.keys():
                    edges_dict[src] = []
                edges_dict[src].append(dest)
                num_edges += 1

    # print(edges_dict) 
    
    # start convertion
    # print(dest_file_path)
    with open(dest_file_path, 'w') as f:
        
        # write number of nodes
        f.write(f"{num_nodes}\n")
        
        # write nodes
        for node_id, node_label in nodes_dict.items():
            f.write(f"{node_id} {node_label}\n")
        
        for node_id in nodes_dict.keys():
            if node_id in edges_dict.keys():
                f.write(f"{len(edges_dict[node_id])}\n")
                for dest in edges_dict[node_id]:
                    f.write(f"{node_id} {dest}\n")
            else:
                f.write(f"0\n")
                
    f.close()
        


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--src_folder_path', 
                        type=str,
                        default='/home/frosa/dataset/EGSM_GRAPHS/dblp')
    parser.add_argument('--dest_folder_path', 
                        type=str,
                        default='/home/frosa/dataset/EGSM_GRAPHS/dblp/VF_format')
    parser.add_argument('--graph_path', type=str,
                        default='')
    args = parser.parse_args()

    os.makedirs(args.dest_folder_path, exist_ok=True)

    # Convert EGSM graphs to VF-Format and save them in the destination folder
    label_folders = glob.glob(os.path.join(args.src_folder_path, 'label_*'))
    
    for label_folder in label_folders:
        print(f"Processing {label_folder}...")
        label_folder_name = os.path.basename(label_folder)
        dest_path = os.path.join(args.dest_folder_path, label_folder_name)
        os.makedirs(dest_path, exist_ok=True)
        
        # 1. Convert data graphs
        data_graphs = glob.glob(os.path.join(label_folder, 'data.graph'))
        if len(data_graphs) == 0:
            print(f"No data.graph file found in {label_folder}")
            raise FileNotFoundError(f"No data.graph file found in {label_folder}")
        else:
            for data_graph in data_graphs:
                dest_file_path = os.path.join(dest_path, 'data.grf')
                convert(data_graph, dest_file_path)
        
        # 2. Convert query graphs
        query_graphs_folder = os.path.join(label_folder, 'query_graph')
        query_size_folders = glob.glob(os.path.join(query_graphs_folder, '*'))
        if len(query_size_folders) == 0:
            print(f"No query_graph file found in {label_folder}")
            raise FileNotFoundError(f"No query_graph file found in {label_folder}")
        else:
            for query_graph in query_size_folders:
                query_size = os.path.basename(query_graph)
                dest_query_size_folder = os.path.join(dest_path, 'query_graph', query_size)
                os.makedirs(dest_query_size_folder, exist_ok=True)
                query_graph_files = glob.glob(os.path.join(query_graph, 'Q_*'))
                
                for query_graph_file in query_graph_files:
                    query_graph_file_name = os.path.basename(query_graph_file)
                    dest_query_graph_file_path = os.path.join(dest_query_size_folder, f"{query_graph_file_name}.sub.grf")
                    convert(query_graph_file, dest_query_graph_file_path)