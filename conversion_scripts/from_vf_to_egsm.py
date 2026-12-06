import argparse
import glob
import os
from collections import OrderedDict
from collections import defaultdict


def convert(src_file_path, dest_file_path):

    # open file
    with open(src_file_path) as f:

        # read lines
        lines = f.readlines()

        num_nodes = 0
        nodes_dict = OrderedDict()
        edges = set()
        num_edges = 0
        
        for line_indx, line in enumerate(lines):
            if line_indx == 0:
                num_nodes = int(line.split('\n')[0])
                print(f"Number of nodes: {num_nodes}")
            
            elif(line_indx - 1) < num_nodes:
                line_elements = line.split(' ')
                vertex_label = int(line_elements[1].split('\n')[0])
                nodes_dict[int(line_elements[0])] = vertex_label # id, label
            
            line_elements = line.split(' ')
            if ((line_indx - 1) >= num_nodes and (len(line_elements) == 1)):
                # original file may report number of edges here; we'll rebuild the
                # actual number after deduplication
                num_edges += int(line_elements[0])
            
            
            # EGSM treats every edge as undirected internally. Store each edge
            # canonically so output adjacency lists remain sorted after loading.
            elif ((line_indx - 1) >= num_nodes and (len(line_elements) == 2)):
                src = int(line_elements[0])
                dest = int(line_elements[1].split('\n')[0])

                if src == dest:
                    edge = (src, dest)
                else:
                    edge = (min(src, dest), max(src, dest))
                edges.add(edge)
    # print(edges_dict) 
    # start convertion
    print(f"Writing to file {dest_file_path}")

    # recompute num_edges after deduplication
    actual_num_edges = len(edges)

    node_degree = defaultdict(int)
    for src, dest in edges:
        if src == dest:
            node_degree[src] += 1
        else:
            node_degree[src] += 1
            node_degree[dest] += 1

    with open(dest_file_path, 'w') as f:
        # EGSM expects: t N M
        f.write(f"t {num_nodes} {actual_num_edges}\n")

        # write vertices; ensure degree is present for isolated vertices
        for node_id, node_label in nodes_dict.items():
            degree = node_degree.get(node_id, 0)
            f.write(f"v {node_id} {node_label} {degree}\n")

        # write edges sorted in ascending order (by src, then dest)
        for src, dest in sorted(edges):
            f.write(f"e {src} {dest}\n")
        


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--src_folder_path', type=str,
                        default='/dataset/DBLP')
    parser.add_argument('--dest_folder_path', type=str,
                        default='/dataset/DBLP/GSI_format')
    parser.add_argument('--graph_path', type=str,
                        default='')
    args = parser.parse_args()

    print(f"Loading files from {os.path.join(args.src_folder_path, args.graph_path)}")
    src_graph_paths = glob.glob(os.path.join(
        args.src_folder_path, args.graph_path, "*.grf"))
    
    if args.graph_path != '':
        if "original_labels" in args.graph_path:
            src_graph_paths.sort(key=lambda x: (int(x.split('/')[-1].split('.sub.grf')[0].split('_')[-1])))
        else:
            src_graph_paths.sort(key=lambda x: (int(x.split('/')[-1].split('connected_query_')[-1].split('_')[0])))
    
    print(src_graph_paths)

    out_folder = os.path.join(os.path.join(
        args.dest_folder_path, args.graph_path))
    if not os.path.isdir(out_folder):
        os.makedirs(out_folder, exist_ok=True)

    for indx, graph_path in enumerate(src_graph_paths):
        # if indx == 0:
        file_name = graph_path.split('/')[-1]
        print(f"Converting file {graph_path}")
        convert(src_file_path=graph_path,
                dest_file_path=os.path.join(out_folder, file_name))
