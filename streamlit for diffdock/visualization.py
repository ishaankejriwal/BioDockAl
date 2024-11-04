# Install necessary libraries if not already installed
# Uncomment the following line to install the required libraries
# !pip install py3Dmol rdkit ipywidgets

import py3Dmol
from rdkit import Chem
import ipywidgets as widgets
from IPython.display import display
import glob
import json
import os

# Function for coloring console output
def ansi_color(text, color):
    colors = {
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "reset": "\033[0m"
    }
    return f"{colors[color]}{text}{colors['reset']}"

# Function to load docking poses from SDF files
def load_poses_from_sdf(directory):
    sdf_files = glob.glob(os.path.join(directory, 'rank*.sdf'))  # Load SDF files from current directory
    poses = []
    
    for sdf_file in sdf_files:
        supplier = Chem.SDMolSupplier(sdf_file)
        for mol in supplier:
            if mol is not None:
                poses.append(mol)  
    return poses

# Function to update the viewer with the selected pose
def update_viewer(pose_index):
    view = py3Dmol.view(width=1200, height=900)
    
    # Add the protein model
    view.addModel(protein_pdb, 'pdb')
    view.setStyle({'model': 0}, {'cartoon': {'color': 'white', 'opacity': 0.7}})
    view.setViewStyle({'style':'outline','color':'black','width':0.03})
    Prot = view.getModel()
    Prot.setStyle({'cartoon':{'arrows':True, 'tubes':True, 'style':'oval', 'color':'white'}})
    view.addSurface(py3Dmol.VDW, {'opacity':0.4, 'color':'white'})
    
    # Add the selected docking pose
    pose = poses[pose_index]
    pose_block = Chem.MolToMolBlock(pose)
    view.addModel(pose_block, 'mol')
    view.setStyle({'model': 1}, {'stick': {'radius': 0.3, 'colorscheme': 'magentaCarbon'}})
    view.addSurface(py3Dmol.VDW, {'opacity': 0.7, 'colorscheme': 'magentaCarbon'}, {'model': 1})
    
    score = round(confidence_scores[pose_index], 3)
    score_color = "green" if score > -0.5 else "blue" if score >= -1.5 else "red"
    print(f"Loaded {ansi_color(ligand_name, 'magenta')} with confidence score: {ansi_color(confidence_scores[pose_index], score_color)}")
    
    view.zoomTo()
    return view.update()

# Load the protein model from PDB file
protein_file_path = 'my_protein.pdb'  # Update with your actual file path
with open(protein_file_path, 'r') as f:
    protein_pdb = f.read()

# Specify the directory containing the docked poses in SDF format
ligand_name = 'my_ligand'
directory = '.'  # Current directory where SDF and JSON files are located
poses = load_poses_from_sdf(directory)

# Verify the number of poses loaded
print(f"Number of poses loaded: {len(poses)}")

# Load confidence scores from output.json
output_json_path = os.path.join(directory, 'output.json')  # Ensure this path is correct
with open(output_json_path, 'r') as file:
    data = json.load(file)
    confidence_scores = data['position_confidence']  # List of floats

# Create a slider widget for pose selection
pose_slider = widgets.IntSlider(
    value=0,
    min=0,
    max=len(poses) - 1,
    step=1,
    description='Pose:',
    continuous_update=False,
    orientation='horizontal',
    readout=True,
    readout_format='d'
)

# Function to update viewer when slider value changes
def on_slider_change(change):
    update_viewer(change['new'])

# Link the slider to the update viewer function
pose_slider.observe(on_slider_change, names='value')

# Display the slider
display(pose_slider)

# Initial visualization
update_viewer(pose_slider.value)
