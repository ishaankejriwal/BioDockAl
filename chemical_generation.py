import streamlit as st
from rdkit import Chem
from rdkit.Chem import AllChem
import py3Dmol
import streamlit.components.v1 as components


class SMILESViewer:
    def __init__(self):
        self.view = None

    def smiles_to_3d_view(self, smiles: str):
        mol = Chem.MolFromSmiles(smiles)
        if mol:
            mol = Chem.AddHs(mol)
            AllChem.EmbedMolecule(mol, AllChem.ETKDG())
            AllChem.UFFOptimizeMolecule(mol)
            mb = Chem.MolToMolBlock(mol)
            # Increase the width and height to make the model bigger
            self.view = py3Dmol.view(width=800, height=600)
            self.view.addModel(mb, 'mol')
            self.view.setStyle({'stick': {}})
            self.view.zoomTo()
        else:
            self.view = None

    def display(self):
        if self.view:
            # Increase width and height for the HTML view
            view_html = self.view._make_html()
            components.html(view_html, width=800, height=600)
        else:
            st.error("Invalid SMILES string. Please try again.")

    def run(self):
        st.title("3D Chemical Structure Visualization")
        smiles_input = st.text_input("Enter a SMILES string", "CCO")
        if smiles_input:
            self.smiles_to_3d_view(smiles_input)
            self.display()