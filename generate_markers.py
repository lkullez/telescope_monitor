# ArUco Marker Generator for Telescope Monitoring
# Generate printable ArUco markers for telescope positioning

import cv2
import numpy as np
import os
import argparse

def generate_aruco_marker(marker_id, marker_size=200, marker_dict="DICT_6X6_250", 
                         border_bits=1, output_dir="markers"):
    """
    Generate a single ArUco marker.
    
    Args:
        marker_id (int): Unique ID for the marker
        marker_size (int): Size of the marker in pixels
        marker_dict (str): ArUco dictionary type
        border_bits (int): Border size in bits
        output_dir (str): Output directory
    
    Returns:
        str: Path to the generated marker image
    """
    
    # Get ArUco dictionary
    aruco_dicts = {
        "DICT_4X4_50": cv2.aruco.DICT_4X4_50,
        "DICT_4X4_100": cv2.aruco.DICT_4X4_100,
        "DICT_4X4_250": cv2.aruco.DICT_4X4_250,
        "DICT_4X4_1000": cv2.aruco.DICT_4X4_1000,
        "DICT_5X5_50": cv2.aruco.DICT_5X5_50,
        "DICT_5X5_100": cv2.aruco.DICT_5X5_100,
        "DICT_5X5_250": cv2.aruco.DICT_5X5_250,
        "DICT_5X5_1000": cv2.aruco.DICT_5X5_1000,
        "DICT_6X6_50": cv2.aruco.DICT_6X6_50,
        "DICT_6X6_100": cv2.aruco.DICT_6X6_100,
        "DICT_6X6_250": cv2.aruco.DICT_6X6_250,
        "DICT_6X6_1000": cv2.aruco.DICT_6X6_1000,
        "DICT_7X7_50": cv2.aruco.DICT_7X7_50,
        "DICT_7X7_100": cv2.aruco.DICT_7X7_100,
        "DICT_7X7_250": cv2.aruco.DICT_7X7_250,
        "DICT_7X7_1000": cv2.aruco.DICT_7X7_1000,
        "DICT_ARUCO_ORIGINAL": cv2.aruco.DICT_ARUCO_ORIGINAL
    }
    
    if marker_dict not in aruco_dicts:
        print(f"Unknown dictionary {marker_dict}, using DICT_6X6_250")
        marker_dict = "DICT_6X6_250"
    
    # Updated: Use cv2.aruco.Dictionary() instead of Dictionary_get
    aruco_dict = cv2.aruco.getPredefinedDictionary(aruco_dicts[marker_dict])
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate marker image
    marker_image = np.zeros((marker_size, marker_size), dtype=np.uint8)
    marker_image = cv2.aruco.generateImageMarker(aruco_dict, marker_id, marker_size, marker_image, border_bits)
    
    # Save marker
    filename = f"marker_{marker_dict}_{marker_id}_{marker_size}px.png"
    filepath = os.path.join(output_dir, filename)
    cv2.imwrite(filepath, marker_image)
    
    print(f"Generated marker ID {marker_id}: {filepath}")
    return filepath

def generate_marker_sheet(marker_ids, markers_per_row=3, marker_size=150, 
                         spacing=50, marker_dict="DICT_6X6_250", output_dir="markers"):
    """
    Generate a sheet with multiple ArUco markers for printing.
    
    Args:
        marker_ids (list): List of marker IDs to generate
        markers_per_row (int): Number of markers per row
        marker_size (int): Size of each marker in pixels
        spacing (int): Spacing between markers in pixels
        marker_dict (str): ArUco dictionary type
        output_dir (str): Output directory
    
    Returns:
        str: Path to the generated marker sheet
    """
    
    # Get ArUco dictionary
    aruco_dicts = {
        "DICT_4X4_50": cv2.aruco.DICT_4X4_50,
        "DICT_4X4_100": cv2.aruco.DICT_4X4_100,
        "DICT_4X4_250": cv2.aruco.DICT_4X4_250,
        "DICT_4X4_1000": cv2.aruco.DICT_4X4_1000,
        "DICT_5X5_50": cv2.aruco.DICT_5X5_50,
        "DICT_5X5_100": cv2.aruco.DICT_5X5_100,
        "DICT_5X5_250": cv2.aruco.DICT_5X5_250,
        "DICT_5X5_1000": cv2.aruco.DICT_5X5_1000,
        "DICT_6X6_50": cv2.aruco.DICT_6X6_50,
        "DICT_6X6_100": cv2.aruco.DICT_6X6_100,
        "DICT_6X6_250": cv2.aruco.DICT_6X6_250,
        "DICT_6X6_1000": cv2.aruco.DICT_6X6_1000,
        "DICT_7X7_50": cv2.aruco.DICT_7X7_50,
        "DICT_7X7_100": cv2.aruco.DICT_7X7_100,
        "DICT_7X7_250": cv2.aruco.DICT_7X7_250,
        "DICT_7X7_1000": cv2.aruco.DICT_7X7_1000,
        "DICT_ARUCO_ORIGINAL": cv2.aruco.DICT_ARUCO_ORIGINAL
    }
    
    if marker_dict not in aruco_dicts:
        print(f"Unknown dictionary {marker_dict}, using DICT_6X6_250")
        marker_dict = "DICT_6X6_250"
    
    aruco_dict = cv2.aruco.getPredefinedDictionary(aruco_dicts[marker_dict])
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Calculate sheet dimensions
    num_rows = (len(marker_ids) + markers_per_row - 1) // markers_per_row
    sheet_width = markers_per_row * marker_size + (markers_per_row + 1) * spacing
    sheet_height = num_rows * marker_size + (num_rows + 1) * spacing
    
    # Create white background
    sheet = np.ones((sheet_height, sheet_width), dtype=np.uint8) * 255
    
    # Place markers on sheet
    for i, marker_id in enumerate(marker_ids):
        row = i // markers_per_row
        col = i % markers_per_row
        
        # Generate marker
        marker_img = np.zeros((marker_size, marker_size), dtype=np.uint8)
        marker_img = cv2.aruco.generateImageMarker(aruco_dict, marker_id, marker_size, marker_img)
        
        # Calculate position
        x = col * (marker_size + spacing) + spacing
        y = row * (marker_size + spacing) + spacing
        
        # Place marker on sheet
        sheet[y:y+marker_size, x:x+marker_size] = marker_img
        
        # Add marker ID label
        label = f"ID: {marker_id}"
        font_scale = 0.5
        font_thickness = 1
        font_color = 0  # Black
        
        # Calculate text size and position
        (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 
                                                      font_scale, font_thickness)
        text_x = x + (marker_size - text_width) // 2
        text_y = y + marker_size + 20
        
        cv2.putText(sheet, label, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX,
                   font_scale, font_color, font_thickness)
    
    # Save sheet
    filename = f"marker_sheet_{marker_dict}_{len(marker_ids)}markers.png"
    filepath = os.path.join(output_dir, filename)
    cv2.imwrite(filepath, sheet)
    
    print(f"Generated marker sheet with {len(marker_ids)} markers: {filepath}")
    return filepath

def main():
    parser = argparse.ArgumentParser(description="ArUco Marker Generator for Telescope Monitoring")
    parser.add_argument("--ids", required=True, help="Comma-separated list of marker IDs (e.g., 0,1,2,3)")
    parser.add_argument("--dict", default="DICT_6X6_250", help="ArUco dictionary type")
    parser.add_argument("--size", type=int, default=200, help="Marker size in pixels")
    parser.add_argument("--sheet", action="store_true", help="Generate a sheet with all markers")
    parser.add_argument("--individual", action="store_true", help="Generate individual marker files")
    parser.add_argument("--output-dir", default="markers", help="Output directory")
    parser.add_argument("--markers-per-row", type=int, default=3, help="Markers per row in sheet")
    parser.add_argument("--spacing", type=int, default=50, help="Spacing between markers in sheet")
    
    args = parser.parse_args()
    
    # Parse marker IDs
    marker_ids = [int(x.strip()) for x in args.ids.split(',')]
    
    print(f"Generating ArUco markers: {marker_ids}")
    print(f"Dictionary: {args.dict}")
    print(f"Marker size: {args.size}px")
    
    generated_files = []
    
    # Generate individual markers
    if args.individual or not args.sheet:
        for marker_id in marker_ids:
            filepath = generate_aruco_marker(
                marker_id=marker_id,
                marker_size=args.size,
                marker_dict=args.dict,
                output_dir=args.output_dir
            )
            generated_files.append(filepath)
    
    # Generate marker sheet
    if args.sheet:
        filepath = generate_marker_sheet(
            marker_ids=marker_ids,
            markers_per_row=args.markers_per_row,
            marker_size=args.size,
            spacing=args.spacing,
            marker_dict=args.dict,
            output_dir=args.output_dir
        )
        generated_files.append(filepath)
    
    print(f"\nGenerated {len(generated_files)} file(s):")
    for filepath in generated_files:
        print(f"  {filepath}")
    
    print(f"\nTelescope Monitoring Tips:")
    print(f"1. Print the markers on white paper")
    print(f"2. Maintain the white border around each marker")
    print(f"3. Attach markers securely to your telescope")
    print(f"4. Ensure good lighting for detection")
    print(f"5. Test detection before closing the observatory roof")

if __name__ == "__main__":
    main()