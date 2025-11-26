'''
    Author: Antoine Falisse    
    Modified by: A. Gatti for OAI pipeline

    This script uses OpenSimAD to generate a CasADi external function.
    
    Given an OpenSim model provided as an .osim file, this script generates a
    C++ file with a function F building the musculoskeletal model
    programmatically and running, among other, inverse dynamics. The C++ file
    is then compiled as an application which is run to generate the expression
    graph underlying the function F. From this expression graph, CasADi can
    generate C code containing the function F and its Jacobian in a format
    understandable by CasADi. This code is finally compiled as a dynamically
    linked library that can be imported when formulating trajectory
    optimization problems with CasADi.
    
    The function F takes as:
        - INPUTS: 
            - joint positions and velocities (intertwined)
            - joint accelerations
        - OUTPUTS:
            - joint torques
            - ground reaction forces
            - ground reaction moments
            - body origins
            
    You can adjust the script generateExternalFunction to modify the inputs or
    outputs.
            
    This script also saves a dictionnary F_map with the indices of the
    outputs of F. E.g., the left hip flexion index is given by 
    F_map['residuals']['hip_flexion_l'].
            
    See concrete example of how the function F can be used here:
        https://github.com/antoinefalisse/predsim_tutorial    


Usage:
    conda activate predsim_tutorial
    python main_wcb.py --subject_id 9000296 --simulations_dir /path/to/Simulations --validation_template_dir /path/to/templates

'''

import os
import sys
from pathlib import Path

# Add the opensimAD directory to the path so utilities can be imported
# regardless of where this script is called from
script_dir = Path(__file__).parent.resolve()
if str(script_dir) not in sys.path:
    sys.path.insert(0, str(script_dir))
    
from utilities import generateExternalFunction

# =============================================================================
# ARGUMENT PARSING
# =============================================================================
import argparse
parser = argparse.ArgumentParser(description='Generate CasADi external function for a scaled OpenSim model')
parser.add_argument('--subject_id', type=str, required=True,
                    help='Subject ID (e.g., 9000296)')
parser.add_argument('--simulations_dir', type=str, 
                    default='/dataNAS/people/aagatti/projects/pred_sim_OAI/Data/Simulations',
                    help='Path to Simulations directory containing subject model folders')
parser.add_argument('--validation_template_dir', type=str,
                    default='/dataNAS/people/aagatti/projects/pred_sim_OAI/OAI_Orchestration/templates/_validation_template',
                    help='Path to validation template directory (for ID verification)')
args = parser.parse_args()

subject_id = args.subject_id
simulations_dir = Path(args.simulations_dir)
validation_template_dir = Path(args.validation_template_dir)

# =============================================================================
# PATHS
# =============================================================================
path_model_folder = simulations_dir / subject_id
model_base_name = f'Hamner_modified_{subject_id}_scaled'
path_model = path_model_folder / (model_base_name + '.osim')
path_save_results = path_model_folder

print(f"Subject ID: {subject_id}")
print(f"Model path: {path_model}")
print(f"Save results to: {path_save_results}")
print(f"Validation template: {validation_template_dir}")

# Generate external function.
generateExternalFunction(
    str(path_model), 
    str(path_save_results), 
    str(validation_template_dir),
    outputFilename=model_base_name
)

# Example (not recommended).
# You can also directly provide a cpp file and use the built-in utilities to
# build the corresponding dll. Note that with this approach, you will not get
# the F_map output.
# from utilities import buildExternalFunction
# nCoordinates = 31
# buildExternalFunction(outputFilename, pathModelFolder, 3*nCoordinates, 
#                       compiler=compiler)
