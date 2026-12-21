import os
import py3Dmol
import requests
import streamlit as st
import streamlit.components.v1 as components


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
                st.error("NVIDIA API key is required. Configure NVIDIA_API_KEY in secrets or enter it above.")
            elif pdb_file and sdf_file:
                try:
                    pdb_text = pdb_file.getvalue().decode("utf-8", errors="ignore")
                    sdf_text = sdf_file.getvalue().decode("utf-8", errors="ignore")
                    with st.spinner("Running DiffDock on NVIDIA API (this may take 30–120 seconds)..."):
                        result = self.submit_diffdock_job(
                            api_key=api_key,
                            pdb_text=pdb_text,
                            sdf_text=sdf_text,
                            poses=int(poses),
                            divisions=int(divisions),
                            steps=int(steps),
                            save_trajectory=(trajectory == "yes"),
                        )
                    st.session_state["diffdock_result"] = result
                    st.session_state["diffdock_protein"] = pdb_text
                    st.success("Docking completed successfully!")
                except requests.exceptions.HTTPError as e:
                    detail = e.response.text if e.response is not None else ""
                    st.error(f"HTTP Error: {e}\n\n{detail}")
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.warning("Please upload both PDB and SDF files.")

        if "diffdock_result" in st.session_state:
            self._render_results(
                st.session_state["diffdock_result"],
                st.session_state.get("diffdock_protein", ""),
            )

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

    def _render_results(self, result, fallback_protein):
        ligand_positions = result.get("ligand_positions", [])
        confidence_scores = result.get("position_confidence", [])
        protein_pdb = result.get("protein") or fallback_protein

        if ligand_positions and protein_pdb:
            st.subheader("3D Docked Pose Visualization")
            pose_idx = (
                st.slider("Select Docked Pose", 0, len(ligand_positions) - 1, 0)
                if len(ligand_positions) > 1
                else 0
            )

            if pose_idx < len(confidence_scores):
                st.write(f"**Pose {pose_idx + 1}** — Confidence Score: **{confidence_scores[pose_idx]:.3f}**")

            view = py3Dmol.view(width=900, height=600)
            view.addModel(protein_pdb, "pdb")
            view.setStyle({"model": 0}, {"cartoon": {"color": "white", "opacity": 0.75}})
            view.addModel(ligand_positions[pose_idx], "sdf")
            view.setStyle({"model": 1}, {"stick": {"radius": 0.3, "colorscheme": "magentaCarbon"}})
            view.zoomTo({"model": 1})
            components.html(view._make_html(), height=620, width=920)

            st.download_button(
                label=f"Download Pose {pose_idx + 1} (.sdf)",
                data=ligand_positions[pose_idx],
                file_name=f"diffdock_pose_{pose_idx + 1}.sdf",
                mime="chemical/x-mdl-sdfile",
            )

        with st.expander("Raw DiffDock JSON Response"):
            st.json({k: v for k, v in result.items() if k not in ("protein", "trajectory")})
