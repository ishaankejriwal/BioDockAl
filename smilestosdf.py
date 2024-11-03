import streamlit as st
from rdkit import Chem
from rdkit.Chem import AllChem
import os

class SMILESToSDFConverter:
    def convert_smiles_to_sdf(self, smiles):
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                st.error("Invalid SMILES string!")
                return None

            # Generate 3D coordinates for the molecule
            mol = Chem.AddHs(mol)
            AllChem.EmbedMolecule(mol)
            AllChem.UFFOptimizeMolecule(mol)

            # Convert molecule to SDF format
            sdf_filename = "output_molecule.sdf"
            writer = Chem.SDWriter(sdf_filename)
            writer.write(mol)
            writer.close()

            return sdf_filename

        except Exception as e:
            st.error(f"Error converting SMILES to SDF: {e}")
            return None

    def run(self):
        st.markdown("# SMILES to SDF Converter")
        st.write("This tool converts a SMILES string into an SDF file with 3D coordinates.")

        # Input: SMILES string
        smiles_input = st.text_area("Enter SMILES string", height=100)

        if st.button("Convert to SDF"):
            if smiles_input:
                sdf_file = self.convert_smiles_to_sdf(smiles_input)
                if sdf_file:
                    st.success(f"SMILES converted to SDF successfully!")
                    with open(sdf_file, "rb") as file:
                        btn = st.download_button(label="Download SDF file", data=file, file_name=sdf_file, mime="chemical/x-mdl-sdfile")
            else:
                st.error("Please enter a SMILES string.")
