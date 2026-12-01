#!/usr/bin/env python3
"""Generate deterministic Windows AMD64 COFF resource object (.syso) embedding
an RT_MANIFEST (Type=24, ID=1, Lang=1033) with Per-Monitor V2 DPI Awareness.

Zero external dependencies; Go (`GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build`)
automatically links `rsrc_windows_amd64.syso` into the PE `.rsrc` section.
"""

from pathlib import Path
import struct

MANIFEST_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
  <assemblyIdentity
      version="1.2.5.0"
      processorArchitecture="amd64"
      name="MemberHierarchyTree.Desktop"
      type="win32"/>
  <description>Member Hierarchy Tree and Team Diagnostics Desktop App</description>
  <compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1">
    <application>
      <!-- Windows 10 and Windows 11 -->
      <supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/>
      <!-- Windows 8.1 -->
      <supportedOS Id="{1f676c76-80e1-4239-95bb-83d0f6d0da78}"/>
      <!-- Windows 8 -->
      <supportedOS Id="{4a2f28e3-53b9-4441-ba9c-d69d4a4a6e38}"/>
      <!-- Windows 7 -->
      <supportedOS Id="{35138b9a-5d96-4fbd-8e2d-a2440225f93a}"/>
    </application>
  </compatibility>
  <application xmlns="urn:schemas-microsoft-com:asm.v3">
    <windowsSettings>
      <dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true/pm</dpiAware>
      <dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">PerMonitorV2, PerMonitor</dpiAwareness>
      <longPathAware xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">true</longPathAware>
    </windowsSettings>
  </application>
  <trustInfo xmlns="urn:schemas-microsoft-com:asm.v2">
    <security>
      <requestedPrivileges xmlns="urn:schemas-microsoft-com:asm.v3">
        <requestedExecutionLevel level="asInvoker" uiAccess="false"/>
      </requestedPrivileges>
    </security>
  </trustInfo>
</assembly>
""".encode("utf-8")


def build_coff_rsrc_amd64(manifest_bytes: bytes) -> bytes:
    """Build a valid AMD64 COFF object file containing `.rsrc` with RT_MANIFEST(24)/1/1033."""
    # Offsets inside .rsrc section:
    #   0..24   Level 1 (Type=24 RT_MANIFEST)
    #  24..48   Level 2 (ID=1 CREATEPROCESS_MANIFEST_RESOURCE_ID)
    #  48..72   Level 3 (Lang=1033 en-US)
    #  72..88   IMAGE_RESOURCE_DATA_ENTRY (OffsetToData=88, Size=len, CodePage=65001)
    #  88..end  Manifest UTF-8 payload (4-byte padded)
    dir_flag = 0x80000000
    lvl1 = struct.pack("<IIHHHH", 0, 0, 0, 0, 0, 1) + struct.pack("<II", 24, dir_flag | 24)
    lvl2 = struct.pack("<IIHHHH", 0, 0, 0, 0, 0, 1) + struct.pack("<II", 1, dir_flag | 48)
    lvl3 = struct.pack("<IIHHHH", 0, 0, 0, 0, 0, 1) + struct.pack("<II", 1033, 72)
    data_entry = struct.pack("<IIII", 88, len(manifest_bytes), 65001, 0)

    pad_len = (-len(manifest_bytes)) % 4
    rsrc_data = lvl1 + lvl2 + lvl3 + data_entry + manifest_bytes + (b"\x00" * pad_len)
    assert len(lvl1) == 24 and len(lvl2) == 24 and len(lvl3) == 24 and len(data_entry) == 16

    file_hdr_size = 20
    sec_hdr_size = 40
    raw_data_ptr = file_hdr_size + sec_hdr_size
    reloc_ptr = raw_data_ptr + len(rsrc_data)
    reloc_size = 10
    symtab_ptr = reloc_ptr + reloc_size

    # COFF File Header (IMAGE_FILE_MACHINE_AMD64 = 0x8664)
    file_hdr = struct.pack(
        "<HHIIIHH",
        0x8664,       # Machine: AMD64
        1,            # NumberOfSections
        0,            # TimeDateStamp (deterministic)
        symtab_ptr,   # PointerToSymbolTable
        1,            # NumberOfSymbols
        0,            # SizeOfOptionalHeader
        0,            # Characteristics
    )

    # Section Header (.rsrc)
    sec_hdr = struct.pack(
        "<8sIIIIIIHHI",
        b".rsrc\x00\x00\x00",
        0,              # VirtualSize
        0,              # VirtualAddress
        len(rsrc_data), # SizeOfRawData
        raw_data_ptr,   # PointerToRawData
        reloc_ptr,      # PointerToRelocations
        0,              # PointerToLinenumbers
        1,              # NumberOfRelocations
        0,              # NumberOfLinenumbers
        0x40000040,     # IMAGE_SCN_CNT_INITIALIZED_DATA | IMAGE_SCN_MEM_READ
    )

    # Relocation: IMAGE_REL_AMD64_ADDR32NB (3) at offset 72 (IMAGE_RESOURCE_DATA_ENTRY.OffsetToData)
    reloc = struct.pack("<IIH", 72, 0, 3)

    # Symbol 0: static section symbol ".rsrc" (SectionNumber=1, StorageClass=3 IMAGE_SYM_CLASS_STATIC)
    sym0 = struct.pack("<8sIhHBB", b".rsrc\x00\x00\x00", 0, 1, 0, 3, 0)

    # Empty string table (4-byte length = 4)
    strtab = struct.pack("<I", 4)

    return file_hdr + sec_hdr + rsrc_data + reloc + sym0 + strtab


def main() -> None:
    out_path = Path(__file__).resolve().parent / "rsrc_windows_amd64.syso"
    blob = build_coff_rsrc_amd64(MANIFEST_XML)
    out_path.write_bytes(blob)
    print(f"[OK] Generated {out_path} ({len(blob)} bytes, manifest={len(MANIFEST_XML)} bytes)")


if __name__ == "__main__":
    main()
