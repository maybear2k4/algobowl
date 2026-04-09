
from collections import deque

# ------------------------------------------------------------
# Check that all characters in output are valid
# ------------------------------------------------------------
def hasValidCharacters(grid):
    """
    Ensures every character in the output grid is valid.
    """
    valid_chars = {'#', '.', 'H', 'W', 'a', 'b', 'c', 'p'}

    for row in grid:
        for ch in row:
            if ch not in valid_chars:
                return False
    return True


# ------------------------------------------------------------
# Compare input and output grids
# ------------------------------------------------------------
def compareGrids(input_grid, output_grid):
    """
    Ensures:
    - Same dimensions
    - Only allowed modifications:
        '.' <-> 'W'
        'H' <-> 'W'
        'W' <-> '.'
    - Special tiles (#, a, b, c, p) never change
    """

    # Check row count
    if len(input_grid) != len(output_grid):
        return False

    # Check column counts
    for i in range(len(input_grid)):
        if len(input_grid[i]) != len(output_grid[i]):
            return False

    R, C = len(input_grid), len(input_grid[0])

    for r in range(R):
        for c in range(C):
            in_tile = input_grid[r][c]
            out_tile = output_grid[r][c]

            # Special tiles must NOT change
            if in_tile in ('#', 'a', 'b', 'c', 'p'):
                if out_tile != in_tile:
                    return False

            # Walls can only be placed on valid tiles
            if out_tile == 'W':
                if in_tile not in ('.', 'H', 'W'):
                    return False

    return True


# ------------------------------------------------------------
# Compute score of reachable tiles using BFS + portals
# ------------------------------------------------------------
def computeScore(grid, portal_pairs):
    """
    Computes the score of all tiles reachable from the horse.
    """

    R, C = len(grid), len(grid[0])
    horse_pos = None

    # Find horse
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'H':
                horse_pos = (r, c)

    if horse_pos is None:
        return None  # invalid

    # Build portal mapping
    portals = {}
    for r1, c1, r2, c2 in portal_pairs:
        portals[(r1, c1)] = (r2, c2)
        portals[(r2, c2)] = (r1, c1)

    # BFS
    visited = [[False]*C for _ in range(R)]
    q = deque([horse_pos])
    visited[horse_pos[0]][horse_pos[1]] = True

    reachable = set([horse_pos])

    while q:
        r, c = q.popleft()

        # Explore neighbors
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if (0 <= nr < R and 0 <= nc < C and
                not visited[nr][nc] and
                grid[nr][nc] in ('.','H','a','b','c','p')):

                visited[nr][nc] = True
                q.append((nr, nc))
                reachable.add((nr, nc))

        # Portal teleport
        if grid[r][c] == 'p' and (r, c) in portals:
            pr, pc = portals[(r, c)]
            if not visited[pr][pc]:
                visited[pr][pc] = True
                q.append((pr, pc))
                reachable.add((pr, pc))

    # Compute score
    score = 0
    for r, c in reachable:
        tile = grid[r][c]
        if tile in ('.', 'H', 'p'):
            score += 1
        elif tile == 'a':
            score += 11
        elif tile == 'b':
            score -= 4
        elif tile == 'c':
            score += 4

    return score


# ------------------------------------------------------------
# Strong enclosure validation
# ------------------------------------------------------------
def isValidEnclosure(grid, portal_pairs):
    """
    Ensures:
    - Horse cannot reach boundary
    - All blocking is via walls 'W' or water '#'
    """

    R, C = len(grid), len(grid[0])
    horse_pos = None

    # Find horse
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'H':
                horse_pos = (r, c)

    if horse_pos is None:
        return False

    # Portal mapping
    portal_dict = {}
    for r1, c1, r2, c2 in portal_pairs:
        portal_dict[(r1,c1)] = (r2,c2)
        portal_dict[(r2,c2)] = (r1,c1)

    # BFS
    visited = [[False]*C for _ in range(R)]
    q = deque([horse_pos])
    visited[horse_pos[0]][horse_pos[1]] = True

    while q:
        r, c = q.popleft()

        # If we reach boundary → invalid
        if r == 0 or r == R-1 or c == 0 or c == C-1:
            return False

        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc

            if 0 <= nr < R and 0 <= nc < C:
                tile = grid[nr][nc]

                # Walkable tiles
                if tile in ('.','H','a','b','c','p'):
                    if not visited[nr][nc]:
                        visited[nr][nc] = True
                        q.append((nr,nc))

                # If blocked, ensure it's valid
                elif tile not in ('W', '#'):
                    return False

        # Portal traversal
        if grid[r][c] == 'p' and (r,c) in portal_dict:
            pr, pc = portal_dict[(r,c)]
            if not visited[pr][pc]:
                visited[pr][pc] = True
                q.append((pr, pc))

    return True


# ------------------------------------------------------------
# Main validation function
# ------------------------------------------------------------
def checkOutput(input_r, input_c, wall_capacity,
                input_grid, output_score, output_grid, portal_pairs):

    # 0. Character validity
    if not hasValidCharacters(output_grid):
        return False

    # 1. Grid modification rules
    if not compareGrids(input_grid, output_grid):
        return False

    # 2. Ensure exactly one horse
    horse_count = sum(row.count('H') for row in output_grid)
    if horse_count != 1:
        return False

    # 3. Portal positions unchanged
    input_portals = {(r,c) for r in range(input_r) for c in range(input_c)
                     if input_grid[r][c] == 'p'}
    output_portals = {(r,c) for r in range(input_r) for c in range(input_c)
                      if output_grid[r][c] == 'p'}

    if input_portals != output_portals:
        return False

    # 4. Wall budget check
    wall_count = sum(row.count('W') for row in output_grid)
    if wall_count > wall_capacity:
        return False

    # 5. Enclosure validation
    if not isValidEnclosure(output_grid, portal_pairs):
        return False

    # 6. Score validation
    actual_score = computeScore(output_grid, portal_pairs)
    if actual_score is None or actual_score != output_score:
        return False

    return True


# ------------------------------------------------------------
# Main program: file I/O
# ------------------------------------------------------------
def main():
    inputfile = "input_large.txt"
    outputfile = "output_large.txt"

    # Read input
    with open(inputfile,'r') as f:
        wall_capacity = int(f.readline().strip())
        input_r, input_c = map(int, f.readline().split())
        input_grid = [list(f.readline().strip()) for _ in range(input_r)]

        P = int(f.readline().strip())
        portal_pairs = [
            tuple(map(int, f.readline().split()))
            for _ in range(P)
        ]

    # Read output
    with open(outputfile,'r') as f:
        output_score = int(f.readline().strip())
        output_grid = [list(f.readline().strip()) for _ in range(input_r)]

    # Validate
    if checkOutput(input_r, input_c, wall_capacity,
                   input_grid, output_score, output_grid, portal_pairs):
        print("VALID OUTPUT")
    else:
        print("INVALID OUTPUT")


if __name__ == "__main__":
    main()
    
