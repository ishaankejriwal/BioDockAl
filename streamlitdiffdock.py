import glob
import json
import os
import py3Dmol
import streamlit as st
import streamlit.components.v1 as components
from rdkit import Chem

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEMO_DIR = os.path.join(BASE_DIR, "streamlit for diffdock")


class DockingVisualizerApp:
    @staticmethod
    def load_poses_from_sdf(directory):
        sdf_files = sorted(glob.glob(os.path.join(directory, "rank*.sdf")))
        poses = []
        for sdf_file in sdf_files:
            supplier = Chem.SDMolSupplier(sdf_file)
            for mol in supplier:
                if mol is not None:
                    poses.append(mol)
        return poses

    def run(self):
        st.title("3D Docking Pose Viewer (DiffDock Demo)")

        protein_file_path = os.path.join(DEMO_DIR, "my_protein.pdb")
        output_json_path = os.path.join(DEMO_DIR, "output.json")

        if not (os.path.exists(protein_file_path) and os.path.exists(output_json_path)):
            st.error("Demo docking files not found in `streamlit for diffdock/`.")
            return

        with open(protein_file_path, "r") as f:
            protein_pdb = f.read()

        poses = self.load_poses_from_sdf(DEMO_DIR)
        if not poses:
            st.error("No docked pose SDF files found.")
            return

        with open(output_json_path, "r") as f:
            data = json.load(f)
            confidence_scores = data.get("position_confidence", [])

        pose_index = st.slider("Select Pose", 0, len(poses) - 1, 0)

        view = py3Dmol.view(width=1000, height=700)
        view.addModel(protein_pdb, "pdb")
        view.setStyle({"model": 0}, {"cartoon": {"color": "white", "opacity": 0.7}})
        view.setViewStyle({"style": "outline", "color": "black", "width": 0.03})
        prot = view.getModel()
        prot.setStyle({"cartoon": {"arrows": True, "tubes": True, "style": "oval", "color": "white"}})
        view.addSurface(py3Dmol.VDW, {"opacity": 0.4, "color": "white"})

        pose = poses[pose_index]
        pose_block = Chem.MolToMolBlock(pose)
        view.addModel(pose_block, "mol")
        view.setStyle({"model": 1}, {"stick": {"radius": 0.3, "colorscheme": "magentaCarbon"}})
        view.addSurface(py3Dmol.VDW, {"opacity": 0.7, "colorscheme": "magentaCarbon"}, {"model": 1})

        if pose_index < len(confidence_scores):
            st.write(
                f"Loaded **my_ligand** (Pose {pose_index + 1}) with confidence score: **{confidence_scores[pose_index]:.3f}**"
            )

        view.zoomTo()
        components.html(view._make_html(), height=720, width=1020)


if __name__ == "__main__":
    DockingVisualizerApp().run()

