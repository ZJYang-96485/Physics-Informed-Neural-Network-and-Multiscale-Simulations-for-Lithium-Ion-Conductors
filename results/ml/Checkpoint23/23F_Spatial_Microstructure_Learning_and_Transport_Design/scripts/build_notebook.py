"""Create an executed, data-backed review notebook from the released case tables."""
from pathlib import Path
import json
import sys
import tempfile
import nbformat as nbf
from nbclient import NotebookClient
from jupyter_client.kernelspec import KernelSpecManager

root=Path(__file__).resolve().parents[1]
dest=root/"notebooks"/"Checkpoint23F_Executed_Review.ipynb"
dest.parent.mkdir(exist_ok=True)
nb=nbf.v4.new_notebook(metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}})
md=nbf.v4.new_markdown_cell
code=nbf.v4.new_code_cell
nb.cells=[
    md("# Checkpoint 23F — Spatial microstructure learning\n\n"
       "Compare geometry-matched solid-state diffusion simulations, then test input-only predictors and "
       "architecture choices on new meshes. Each statistical parent is a geometry seed. "
       "All transport values describe steady diffusion in a declared numerical setting."),
    code("""from pathlib import Path
import io
import json
import pandas as pd
from PIL import Image
from IPython.display import display
root = Path.cwd()
if not (root / "data").exists():
    root = root.parent
data = root / "data"
read = lambda name: pd.read_csv(data / name)
record = lambda name: json.loads((data / name).read_text(encoding="utf-8"))
core = read("Core_Spatial_Features_and_Transport.csv")
display(core.groupby("partition").agg(geometry_parents=("parent","nunique"),
                                      rows=("id","size"), qualified=("qualified","sum")))
display(record("Statistical_Audit.json"))"""),
    md("## Controlled reconnection\n\nUncertainty intervals resample geometry parents. A resolved pair "
       "exceeds the sum of the two last mesh changes. The independent 2D and 3D contrast estimates refer "
       "to separate geometry cohorts."),
    code("""pairs = read("Independent_Intervention_Summary.csv")
display(pairs[pairs.control.eq("interrupted")].round(4))
im = Image.open(root / "figures" / "Presentation" / "Flagship_Figure_03_Spatial_Connectivity.png")
im.thumbnail((1152, 648))
display(im)"""),
    md("## Independent prediction\n\nReport the different strengths of spatial GP, graph-prior GP and "
       "XGBoost on three fixed datasets. Reference and repeated measurements are clustered by geometry."),
    code("""m = read("Independent_Metrics.csv")
display(m.pivot(index="model", columns="partition", values="MAE_log10").round(4))
a = read("Direct_Paired_Model_Comparisons.csv")
display(a[a.partition.eq("test")].drop(columns="partition").round(5))
display(m[m.model.isin(["GP spatial+graph", "GP graph prior"])][
    ["partition", "model", "parent_joint_coverage", "median_interval_width"]].round(3))"""),
    code("""l = read("Learning_Curve_Parent_Summary.csv")
display(l.pivot(index="fit_parents",columns="model",values="median").round(4))
t = read("Connectivity_Anisotropy_Boundary_Design_Map.csv")
display(t.pivot(index="ratio", columns="beta", values="mean_delta_F").round(3))"""),
    md("## Robust design under uncertain physical inputs\n\nPolicy search costs use the same "
       "number of case queries. Fresh verification is higher resolution. Both nominal and Bayesian "
       "selection give the same architecture as the physics-guided connectivity rule."),
    code("""r = read("Robust_Selected_Architectures.csv")
display(r[["selection", "index", "nominal", "min_F", "robust"]].round(4))
display(record("Robust_Qualified_Mesh_Audit.json")["comparison"])
t = read("Tensor_Class_Design_Contrasts.csv")
display(t[t.control.eq("interrupted")].pivot(index="tensor_class",columns="beta",values="mean_delta_F").round(4))"""),
    md("## Interpretation\n\nThe strongest result is the mesh-resolved arrangement effect at fixed texture. "
       "The spatial formulations learned that contrast within the design domain. Narrower claims about geometry "
       "transfer and inverse design reflect the waisted-family behavior and the shared winner among search strategies. "
       "Primary sources and independent physical validation limits are documented in the reports."),
]
with tempfile.TemporaryDirectory(prefix="checkpoint23f_kernel_") as temp:
    spec=Path(temp)/"checkpoint23f"
    spec.mkdir()
    (spec/"kernel.json").write_text(json.dumps({
        "argv":[sys.executable,"-m","ipykernel_launcher","-f","{connection_file}"],
        "display_name":"Checkpoint 23F Python","language":"python"}),encoding="utf-8")
    manager=KernelSpecManager(kernel_dirs=[temp],ensure_native_kernel=False)
    client=NotebookClient(
        nb,timeout=90,kernel_name="checkpoint23f",resources={"metadata":{"path":str(root)}})
    client.km=client.create_kernel_manager()
    client.km.kernel_spec_manager=manager
    client.execute()
nb.metadata["kernelspec"]={"display_name":"Python 3","language":"python","name":"python3"}
assert all(cell.execution_count and cell.outputs for cell in nb.cells if cell.cell_type=="code")
nbf.write(nb,dest)
print(dest)
