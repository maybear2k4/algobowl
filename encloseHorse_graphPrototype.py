import sys
import networkx

# construct the graph from the input file
def build_graph(filename):

    # create graph
    graph = networkx.Graph()

    # map nodes to list of other nodes we must connect them to (-1, -1, is the dummy escape node since im mapping using tuples)
    node_map = {(-1, -1): []}

    # read in input information
    with open(filename, 'r') as file:
        lines = file.readlines()
        walls = int(lines[0].strip().split()[0])
        rows = int(lines[1].strip().split()[0])
        columns = int(lines[1].strip().split()[1])

    # loop through all rows of grid
    for i in range(0, rows):

        # grab symbols
        cell_symbols = list(lines[i+2].strip())
        
        # grab symbols of next row if this is not the bottom row
        if i != rows-1:
            next_cell_symbols = list(lines[i+3].strip())

        # iterate through columns
        for j in range(0, columns):

            # skip water cells
            if (cell_symbols[j] == '#'):
                continue

            # create node at these coordinates with the correct symbol
            graph.add_node((i, j, cell_symbols[j]))

            # map neighbors
            if not (i, j) in node_map:
                node_map.update({(i, j): []})
            if (i != rows-1  and next_cell_symbols[j] != '#'): # below
                node_map[(i, j)].append((i+1, j, next_cell_symbols[j]))
            if (j != columns-1  and cell_symbols[j+1] != '#'): # right
                node_map[(i, j)].append((i, j+1, cell_symbols[j+1]))
            # since its undirected they only need to be added in one direction

            # connections to escape dummy
            if (i == 0 or i == rows-1 or j == 0 or j == columns-1):
                node_map[(-1, -1)].append((i, j, cell_symbols[j]))

    # add edges
    for node in graph.nodes():
        for next_node in node_map[(node[0], node[1])]:

            # push edge
            graph.add_edge(node, next_node)

    # portal edges
    portals = int(lines[rows+2].strip().split()[0])
    for i in range(rows+3, rows+3+portals):
        p1r = int(lines[i].strip().split()[0])
        p1c = int(lines[i].strip().split()[1])
        p2r = int(lines[i].strip().split()[2])
        p2c = int(lines[i].strip().split()[3])
        graph.add_edge((p1r, p1c, 'p'), (p2r, p2c, 'p'))

    # escape dummy node
    graph.add_node((-1, -1, None))

    # connect dummy node
    for next_node in node_map[(-1, -1)]:
        graph.add_edge((-1, -1, None), next_node)

    # debug printing
    for node in graph.nodes():
        print(f"{node} -> {list(graph.neighbors(node))}")

# main function

# this is it for now
build_graph(sys.argv[1])
