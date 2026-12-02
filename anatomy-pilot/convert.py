import pyvista as pv
from pathlib import Path
p=Path('assets/anatomy/cache/mesh_david_cochlea.vtk')
m=pv.read(p).extract_surface().triangulate().clean()
assert m.n_points>100 and m.n_cells>100
m.save('quality-output/cochlea.stl')
print('Verified mesh:',m.n_points,m.n_cells)
