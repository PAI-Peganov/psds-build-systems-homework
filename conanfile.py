from conan import ConanFile
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import collect_libs


class Pbkdf2Recipe(ConanFile):
    name = "pbkdf2"
    version = "0.1.0"
    package_type = "library"

    settings = "os", "compiler", "build_type", "arch"
    options = {"shared": [True, False], "fPIC": [True, False]}
    default_options = {"shared": False, "fPIC": True,}
    exports_sources = "CMakeLists.txt", "src/*", "include/*", "include/pbkdf2/*"

    def config_options(self):
        if self.settings.os == "Windows":
            self.options.rm_safe("fPIC")

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def requirements(self):
        self.requires("openssl/[>=3 <4]")
        self.requires("cli11/[>=2 <3]")
        self.requires("nlohmann_json/[>=3 <4]")

    def layout(self):
        cmake_layout(self)

    def generate(self):
        deps = CMakeDeps(self)
        deps.generate()
        tc = CMakeToolchain(self)
        tc.variables["BUILD_SHARED_LIBS"] = bool(self.options.shared)
        tc.variables["PBKDF2_PROJECT_VERSION"] = self.version
        fpic = self.options.get_safe("fPIC")
        if fpic is not None:
            tc.variables["CMAKE_POSITION_INDEPENDENT_CODE"] = bool(fpic)
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        cmake = CMake(self)
        cmake.install()

    def package_info(self):
        self.cpp_info.libs = ["pbkdf2"]
        if not self.options.shared:
            self.cpp_info.defines.append("PBKDF2_STATIC")
        self.cpp_info.defines.append(f"PBKDF2_PROJECT_VERSION=\"{self.version}\"")
