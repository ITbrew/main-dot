"""Keep ordinary focus clicks from changing the saved chat placement."""

def intentional_drag(start, current, threshold=5):
    return max(abs(current[0]-start[0]), abs(current[1]-start[1])) >= threshold
