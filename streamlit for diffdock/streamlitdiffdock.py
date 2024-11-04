import streamlit as st
import py3Dmol
from rdkit import Chem
import glob
import json
import os
from stmol import showmol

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

# Load the protein model from PDB file
protein_file_path = 'my_protein.pdb'  # Update with your actual file path
with open(protein_file_path, 'r') as f:
    protein_pdb = f.read()

# Specify the directory containing the docked poses in SDF format
ligand_name = 'my_ligand'  # Static ligand name
directory = '.'  # Current directory where SDF and JSON files are located
poses = load_poses_from_sdf(directory)

# Load confidence scores from output.json
output_json_path = os.path.join(directory, 'output.json')  # Ensure this path is correct
with open(output_json_path, 'r') as file:
    data = json.load(file)
    confidence_scores = data['position_confidence']  # List of floats

# Create a slider for pose selection
pose_index = st.slider('Select Pose', 0, len(poses) - 1, 0)

# Function to update the viewer with the selected pose
def update_viewer(pose_index):
    view = py3Dmol.view(width=1000, height=700)
    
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
    
    # Display the ligand name and confidence score in the Streamlit app
    st.write(f"Loaded **{ligand_name}** with confidence score: **{confidence_scores[pose_index]}**", unsafe_allow_html=True)
    
    view.zoomTo()
    return showmol(view, height=1200, width=1200)

# Initial visualization
update_viewer(pose_index)

