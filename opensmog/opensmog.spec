%global source_commit 5271c0490dff09fab665fb432d776ae23c4af0d1
%global debug_package %{nil}
%global _build_id_links none
%global __strip /bin/true
%global __requires_exclude_from ^%{_libexecdir}/opensmog/.*$

Name:           opensmog
Version:        1.0.0
Release:        1%{?dist}
Summary:        OpenMM system builder for SMOG 2 models

License:        GPL-3.0-or-later AND MIT AND BSD-3-Clause
URL:            https://github.com/CryoMD/cs_reader
Source0:        https://raw.githubusercontent.com/CryoMD/cs_reader/%{source_commit}/opensmog.py

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  patchelf
BuildRequires:  python3.11
BuildRequires:  python3.11-devel
BuildRequires:  python3.11-pip

Requires:       glibc
Requires:       libgcc
Requires:       libstdc++

%description
opensmog converts SMOG 2 topology, coordinate, and force-field files into
serialized OpenMM systems for MDSPACE.

The executable is compiled with Nuitka and includes its private Python
runtime and required Python modules.

%prep
%setup -q -c -T
cp "%{SOURCE0}" opensmog.py

%build
python3.11 -m venv build-venv

build-venv/bin/python -m pip install --upgrade pip

build-venv/bin/python -m pip install \
    nuitka \
    ordered-set \
    zstandard \
    numpy \
    openmm \
    lxml \
    OpenSMOG==1.3

rm -rf build-nuitka

SITE_PACKAGES="$(build-venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')"

OPENMM_PLUGIN_DIR="$(
    find build-venv \
        -type f \
        -name 'libOpenMMCPU.so' \
        -printf '%h\n' \
        -quit
)"

test -n "${OPENMM_PLUGIN_DIR}"

echo "OpenMM plugin directory: ${OPENMM_PLUGIN_DIR}"
ls -la "${OPENMM_PLUGIN_DIR}"

env \
    CPPFLAGS="" \
    CFLAGS="-O2" \
    CXXFLAGS="-O2" \
    LDFLAGS="" \
    build-venv/bin/python -m nuitka \
        --standalone \
        --deployment \
        --lto=no \
        --static-libpython=no \
        --output-dir=build-nuitka \
        --output-filename=opensmog \
        --include-package=numpy \
        --include-package=openmm \
        --include-package-data=openmm \
        --include-package=OpenSMOG \
        --include-data-files="${SITE_PACKAGES}/OpenSMOG/share/OpenSMOG.xsd=OpenSMOG/share/OpenSMOG.xsd" \
        opensmog.py

install -d \
    build-nuitka/opensmog.dist/openmm_plugins

cp -a \
    "${OPENMM_PLUGIN_DIR}/." \
    build-nuitka/opensmog.dist/openmm_plugins/

test -f \
    build-nuitka/opensmog.dist/openmm_plugins/libOpenMMCPU.so

ldd \
    build-nuitka/opensmog.dist/openmm_plugins/libOpenMMCPU.so

%install
rm -rf %{buildroot}

install -d %{buildroot}%{_libexecdir}/opensmog
install -d %{buildroot}%{_bindir}

cp -a \
    build-nuitka/opensmog.dist/. \
    %{buildroot}%{_libexecdir}/opensmog/

ln -s \
    ../libexec/opensmog/opensmog \
    %{buildroot}%{_bindir}/opensmog

test -x \
    %{buildroot}%{_libexecdir}/opensmog/opensmog

test -f \
    %{buildroot}%{_libexecdir}/opensmog/openmm_plugins/libOpenMMCPU.so

%check
export PYTHONNOUSERSITE=1
unset PYTHONPATH
unset PYTHONHOME

export OPENMM_PLUGIN_DIR="%{buildroot}%{_libexecdir}/opensmog/openmm_plugins"

%{buildroot}%{_libexecdir}/opensmog/opensmog --help
%{buildroot}%{_bindir}/opensmog --help

SITE_PACKAGES="$(build-venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')"
FIXTURE_DIR="${SITE_PACKAGES}/OpenSMOG/share/tests/2ci2.CA"
%{buildroot}%{_bindir}/opensmog \
    --gro "${FIXTURE_DIR}/frame.0.gro" \
    --top "${FIXTURE_DIR}/opentest.top" \
    --xml "${FIXTURE_DIR}/opentest.xml" \
    --output system.xml
test -s system.xml

%files
%{_bindir}/opensmog
%{_libexecdir}/opensmog/

%changelog
* Thu Dec 10 2026 Benjamin Gallois - 1.0.0-1
- Initial RPM package
