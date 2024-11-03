import streamlit as st

def science():
    st.title("Scientific Breakdown of Drug Discovery Components")
    st.header("1. RDKit 3D Visualization")
    st.write("""
        At the heart of understanding drug behavior is the 3D structure of molecules. Molecules interact with biological targets, 
        such as proteins, based on their shape and how their atoms are arranged in space. Our platform leverages the RDKit library 
        to visualize the 3D configuration of chemical compounds, allowing researchers to observe molecular shapes, bonding patterns, 
        and key structural features. This insight helps in predicting how well a molecule might bind to a target protein, which is 
        essential in drug design.

        RDKit generates these 3D representations based on molecular data input by the user. With the ability to rotate and zoom 
        into the molecular structure, researchers can study the spatial arrangement of atoms and their connectivity, which can influence 
        a molecule's bioactivity. By visualizing these 3D structures, we can hypothesize how the molecule might interact with specific 
        proteins in the body, opening the door to targeted drug discovery.
    """)

    st.header("2. pIC50 Value Breakdown")
    st.write("""
        A core feature of our platform is the prediction of pIC50 values. The pIC50 value is a logarithmic measure of the 
        potency of a compound to inhibit a particular biological or biochemical function, most often the activity of a protein. 
        It is derived from the IC50 value, which is the concentration of a compound at which it inhibits 50% of its target activity. 
        The pIC50 is calculated as:

        **pIC50 = -log10(IC50)**

        This means that lower IC50 values (indicating a compound is effective at low concentrations) correspond to higher pIC50 values, 
        signifying greater potency. For instance, a compound with a pIC50 value of 7 is more potent than one with a pIC50 of 5. Predicting 
        pIC50 is crucial in drug discovery because it allows researchers to prioritize compounds that have higher potency for further 
        testing.

        Our machine learning model takes a chemical compound as input and predicts its pIC50 value, giving researchers an idea of 
        how effective the compound might be in inhibiting a specific protein target. By providing real-time pIC50 predictions, we enable 
        faster screening of compounds, reducing the time and cost traditionally associated with drug discovery.
    """)

    st.header("3. DiffDock: Protein-Ligand Docking")
    st.write("""
        Protein-ligand docking is a crucial technique used to predict the interaction between a small molecule (ligand) and 
        a protein. This interaction is essential for understanding how a drug might inhibit or activate a protein’s function. 
        In our platform, we use NVIDIA’s DiffDock to simulate the docking process, giving researchers a glimpse into how molecules 
        bind to proteins at the molecular level.

        The docking process works by simulating various possible binding configurations between the ligand and the protein, 
        calculating the most stable configurations based on molecular forces and the shape of the protein’s binding site. DiffDock 
        allows for flexible protein-ligand docking, meaning that both the ligand and the protein can adjust their shapes to achieve 
        optimal binding. This flexibility is important because real-life molecular interactions are dynamic, and the ability of a molecule 
        to adapt to the shape of a protein can affect its binding strength and overall efficacy.

        By using DiffDock, researchers can visualize the most likely docking poses of a ligand with a target protein, helping them 
        understand the strength of the interaction and whether the compound is likely to be an effective drug. This visualization also 
        helps in refining the molecule’s structure to improve its binding affinity, a critical step in optimizing drug candidates.
    """)
