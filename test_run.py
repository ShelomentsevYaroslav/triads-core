from core.pipeline import run_pipeline
from core.config import TriadParams

input_file = "test.xlsm"
output_file = "result.csv"

params = TriadParams(

    L_value=900,
    L_op=1,          # <=

    kink_value=0.1,
    kink_op=1,       # <=

    ratio_min=0.8,
    ratio_max=1.25,

    dh_factor=400,
    dh_op=2,         # >

    require_center_between=True
)

count = run_pipeline(
    input_file,
    output_file,
    params
)

print("Triads found:", count)