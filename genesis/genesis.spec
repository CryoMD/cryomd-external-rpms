%global debug_package %{nil}
%global _lto_cflags %{nil}
Name:           genesis
Version:        2.1.6.3
Release:        0%{?dist}
Summary:        GENESIS molecular dynamics simulation engine

License:        GPLv2
URL:            https://github.com/CryoMD/cryomd-genesis
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-gfortran
BuildRequires:  make
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  openmpi-devel
BuildRequires:  fftw-devel
BuildRequires:  zlib-devel
BuildRequires:  lapack-devel
BuildRequires:  blas-devel

Requires:       openmpi
Provides: libmpi.so.40()(64bit)
Provides: libmpi_mpifh.so.40()(64bit)
Provides: libmpi_usempi_ignore_tkr.so.40()(64bit)
Provides: libmpi_usempif08.so.40()(64bit)
Conflicts:      genesis-nompi

%description
GENESIS (Generalized-Ensemble Simulation System) is a high-performance molecular
dynamics simulation package designed for biomolecular systems. This build is
compatible with MDSPACE and includes the required Fortran configuration flags.

%prep
%autosetup -n cryomd-genesis-%{version}

%build
export PATH="%{_libdir}/openmpi/bin:$PATH"
export LD_LIBRARY_PATH="%{_libdir}/openmpi/lib:${LD_LIBRARY_PATH:-}"
autoreconf -fi
FC=mpif90 \
CC=mpicc \
CXX=mpicxx \
export FFLAGS="%{build_fflags} -fallow-argument-mismatch"
export FCFLAGS="%{build_fflags} -fallow-argument-mismatch"
./configure --prefix=/usr
make

%install
export PATH="%{_libdir}/openmpi/bin:$PATH"
export LD_LIBRARY_PATH="%{_libdir}/openmpi/lib:${LD_LIBRARY_PATH:-}"
make install DESTDIR=%{buildroot}

%files
%{_bindir}/*

%changelog
* Mon Dec 01 2025 Benjamin Gallois <benjamin.gallois@sorbonne-universite.fr> - 2.6.0-0
- Update to GENESIS 2.1.6
* Sat Nov 01 2025 Benjamin Gallois <benjamin.gallois@sorbonne-universite.fr> - 1.4.0-1
- Initial GENESIS build for MDSPACE integration
