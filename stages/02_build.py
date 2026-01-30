import pandas as pd
from rdkit import Chem
from rdkit.Chem import PandasTools
import zipfile
import os
import pyarrow as pa
import pyarrow.parquet as pq

def main():
    zip_path = "download/acd_lotusv9.sdf.zip"
    extract_path = "download"
    sdf_filename = "acd_lotusv9.sdf"
    sdf_path = os.path.join(extract_path, sdf_filename)

    # Unzip if not already extracted
    if not os.path.exists(sdf_path):
        print(f"Extracting {zip_path}...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
    
    print(f"Reading SDF from {sdf_path}...")
    
    # Using RDKit's SDMolSupplier to read the file
    # We will iterate and build a list of dicts to avoid loading everything into RDKit memory at once if possible,
    # though PandasTools.LoadSDF is convenient. Given 270k records, LoadSDF might be heavy but doable.
    # Let's try iterating to be safer and to handle errors gracefully.
    
    suppl = Chem.SDMolSupplier(sdf_path)
    
    data = []
    valid_mols = 0
    
    for i, mol in enumerate(suppl):
        if i % 10000 == 0:
            print(f"Processed {i} molecules...")
            
        if mol is None:
            continue
            
        props = mol.GetPropsAsDict()
        
        # Generate Canonical SMILES
        try:
            smiles = Chem.MolToSmiles(mol, canonical=True)
            props['smiles'] = smiles
        except:
            props['smiles'] = None
            
        # Add InChI Key if available in props or generate it
        # The SDF usually has properties.
        
        data.append(props)
        valid_mols += 1

    print(f"Finished processing. Total valid molecules: {valid_mols}")
    
    if not data:
        print("No data found!")
        exit(1)

    df = pd.DataFrame(data)
    
    # Ensure column names are clean (lowercase, snake_case ideally, but let's just make them string)
    df.columns = [str(c).lower().replace(' ', '_') for c in df.columns]
    
    # Save to parquet
    output_path = "brick/data.parquet"
    print(f"Saving to {output_path}...")
    
    # Handle object columns
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str)
            
    df.to_parquet(output_path, index=False)
    print("Done.")

if __name__ == "__main__":
    main()
