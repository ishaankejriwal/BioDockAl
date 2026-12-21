import os
import requests
import streamlit as st


def _get_nvidia_api_key():
    try:
        secret_key = st.secrets.get("NVIDIA_API_KEY")
        if secret_key:
            return secret_key
    except Exception:
        pass
    return os.getenv("NVIDIA_API_KEY", "")


class DiffDockApp:
    def run(self):
        st.markdown("""
        # NVIDIA DiffDock App
        This app allows you to submit molecular docking jobs using NVIDIA's DiffDock NIM API.
        """)

        api_key = _get_nvidia_api_key()
        if not api_key:
            api_key = st.text_input(
                "NVIDIA NGC API Key",
                type="password",
                help="Set NVIDIA_API_KEY in deployment secrets/env vars, or enter a key here.",
            )

        pdb_file = st.file_uploader("Upload PDB file", type=["pdb"])
        sdf_file = st.file_uploader("Upload SDF file", type=["sdf"])

        poses = st.number_input("Number of Poses", min_value=1, max_value=40, value=5)
        divisions = st.number_input("Time Divisions", min_value=1, max_value=50, value=20)
        steps = st.number_input("Number of Steps", min_value=1, max_value=100, value=18)
        trajectory = st.selectbox("Generate Trajectory?", options=["no", "yes"])

        if st.button("Run DiffDock"):
            if not api_key:
                st.error("NVIDIA API key is required.")
            elif pdb_file and sdf_file:
                try:
                    pdb_text = pdb_file.getvalue().decode("utf-8", errors="ignore")
                    sdf_text = sdf_file.getvalue().decode("utf-8", errors="ignore")
                    result = self.submit_diffdock_job(
                        api_key=api_key,
                        pdb_text=pdb_text,
                        sdf_text=sdf_text,
                        poses=int(poses),
                        divisions=int(divisions),
                        steps=int(steps),
                        save_trajectory=(trajectory == "yes"),
                    )
                    st.success("Docking completed successfully!")
                    st.json({k: v for k, v in result.items() if k not in ("protein", "trajectory")})
                except requests.exceptions.HTTPError as e:
                    detail = e.response.text if e.response is not None else ""
                    st.error(f"HTTP Error: {e}\n\n{detail}")
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.warning("Please upload both PDB and SDF files.")

    def submit_diffdock_job(self, api_key, pdb_text, sdf_text, poses, divisions, steps, save_trajectory):
        url = "https://health.api.nvidia.com/v1/biology/mit/diffdock"

        atom_lines = [line for line in pdb_text.splitlines() if line.startswith("ATOM")]
        if not atom_lines:
            raise ValueError("Uploaded PDB file does not contain any ATOM records.")
        protein_data = "\n".join(atom_lines)

        payload = {
            "protein": protein_data,
            "ligand": sdf_text,
            "ligand_file_type": "sdf",
            "num_poses": poses,
            "time_divisions": divisions,
            "steps": steps,
            "save_trajectory": save_trajectory,
        }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        response = requests.post(url, headers=headers, json=payload, timeout=300)
        response.raise_for_status()
        return response.json()
