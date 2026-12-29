import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components.esp32 import KEY_LIBC_NEWLIB, add_idf_sdkconfig_option, add_src_cmake, idf_version
from esphome.components.esp32.const import KEY_ESP32
from esphome.core import CORE
from esphome.const import CONF_ID

CONF_WALLET = "wallet"
CONF_POOL = "pool"
CONF_PORT = "port"
CONF_POOL_PASSWORD = "pool_password"
CONF_WORKER = "worker"

DEPENDENCIES = ["wifi"]

amerimine_ns = cg.esphome_ns.namespace("amerimine")
AmeriMineComponent = amerimine_ns.class_("AmeriMineComponent", cg.Component)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(AmeriMineComponent),
        cv.Optional(CONF_WALLET): cv.string,
        cv.Optional(CONF_POOL): cv.string,
        cv.Optional(CONF_PORT): cv.int_range(min=1, max=65535),
        cv.Optional(CONF_POOL_PASSWORD): cv.string,
        cv.Optional(CONF_WORKER): cv.string,
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

    if CONF_WALLET in config:
        cg.add(var.set_wallet(config[CONF_WALLET]))
    if CONF_POOL in config:
        cg.add(var.set_pool(config[CONF_POOL]))
    if CONF_PORT in config:
        cg.add(var.set_port(config[CONF_PORT]))
    if CONF_POOL_PASSWORD in config:
        cg.add(var.set_pool_password(config[CONF_POOL_PASSWORD]))
    if CONF_WORKER in config:
        cg.add(var.set_worker(config[CONF_WORKER]))

    # AmeriMine is compiled as an Arduino library so its existing source tree,
    # assembly SHA engine, and board headers remain shared with PlatformIO.
    cg.add_build_flag("-DAMERIMINE_ESPHOME=1")
    cg.add_build_flag("-DESP32_2432S028=1")
    cg.add_build_flag("-DHARDWARE_SHA256=1")
    cg.add_build_flag("-DUSE_DISPLAY=1")
    cg.add_build_flag("-DAUTO_VERSION=\\\"3.0.0-esphome\\\"")
    cg.add_build_flag("-O3")
    cg.add_build_flag("-funroll-loops")
    cg.add_build_flag("-DCORE_0_YIELD_COUNT=512")
    # ESP-IDF 6 removed the legacy VSPI_HOST alias used by TFT_eSPI. On the
    # classic ESP32, VSPI maps to SPI2_HOST.
    cg.add_build_flag("-DVSPI_HOST=SPI2_HOST")

    # Arduino-ESP32 3.x filesystem code calls POSIX directory functions such
    # as rmdir(). ESP-IDF 6 defaults to Picolibc, which does not provide the
    # complete Newlib directory API used by this Arduino VFS layer. Select
    # Newlib for this target and keep ESPHome's stack-size bookkeeping in sync.
    if idf_version() >= cv.Version(6, 0, 0):
        add_idf_sdkconfig_option("CONFIG_LIBC_NEWLIB", True)
        CORE.data[KEY_ESP32][KEY_LIBC_NEWLIB] = True

    # TFT_eSPI uses ESP-IDF Kconfig symbols for its ESP-IDF configuration.
    # PlatformIO-style TFT_* defines do not configure TFT_config.h.
    for option, value in (
        ("CONFIG_TFT_ILI9341_2_DRIVER", True),
        ("CONFIG_TFT_CS", 15),
        ("CONFIG_TFT_DC", 2),
        ("CONFIG_TFT_RST", 12),
        ("CONFIG_ENABLE_BL", True),
        ("CONFIG_TFT_BL", 21),
        ("CONFIG_TFT_MOSI", 13),
        ("CONFIG_TFT_SCLK", 14),
        ("CONFIG_TFT_SPI_FREQUENCY", 55000000),
        ("CONFIG_TFT_SPI_READ_FREQ", 20000000),
        ("CONFIG_TFT_INVERSION_ON", True),
        ("CONFIG_TFT_LOAD_GLCD", True),
        ("CONFIG_TFT_LOAD_FONT2", True),
        ("CONFIG_TFT_LOAD_FONT4", True),
        ("CONFIG_TFT_LOAD_GFXFF", True),
        ("CONFIG_TFT_SMOOTH_FONT", True),
    ):
        add_idf_sdkconfig_option(option, value)

    # CYD ILI9341 display configuration from the known-working PlatformIO env.
    for flag in (
        "USER_SETUP_LOADED=1",
        "ILI9341_2_DRIVER=1",
        "TFT_WIDTH=240",
        "TFT_HEIGHT=320",
        "TFT_INVERSION_ON=1",
        "TFT_MOSI=13",
        "TFT_SCLK=14",
        "TFT_CS=15",
        "TFT_DC=2",
        "TFT_RST=12",
        "TFT_BL=21",
        "TFT_BACKLIGHT_ON=HIGH",
        "SPI_FREQUENCY=55000000",
        "SPI_READ_FREQUENCY=20000000",
        "LOAD_GLCD=1",
        "LOAD_FONT2=1",
        "LOAD_FONT4=1",
        "LOAD_GFXFF=1",
        "SMOOTH_FONT=1",
        "LED_R_PIN=4",
        "LED_G_PIN=16",
        "LED_B_PIN=17",
        "BUTTON_PIN=0",
        "SD_CS_PIN=5",
    ):
        cg.add_build_flag(f"-D{flag}")

    # The project repository is also the PlatformIO library source. This
    # compiles the existing src/ and include/ trees without copying or
    # maintaining a second implementation for ESPHome.
    cg.add_library(
        name="AmeriMine",
        version=None,
        repository="https://github.com/crashoveride720/amerimine.git#esphome-integration",
    )

    # Existing firmware dependencies.
    cg.add_library("bblanchon/ArduinoJson", "^6.21.5")
    cg.add_library("arduino-libraries/NTPClient", "^3.2.1")
    cg.add_library(
        name="OpenFontRender",
        version=None,
        repository="https://github.com/takkaO/OpenFontRender.git#v1.2",
    )
    cg.add_library(
        name="TFT_eSPI",
        version=None,
        repository="https://github.com/Bodmer/TFT_eSPI.git#master",
    )

    # TFT_eSPI includes its extension implementations from TFT_eSPI.cpp.
    # The ESPHome IDF library converter discovers every source under the
    # library root, including standalone font and extension implementation
    # files that TFT_eSPI.cpp includes directly. Keep only TFT_eSPI.cpp in
    # the component target to prevent duplicate and invalid translation units.
    add_src_cmake(r"""
idf_component_get_property(_amerimine_tft_espi_lib TFT_eSPI COMPONENT_LIB)
if(_amerimine_tft_espi_lib)
  get_target_property(_amerimine_tft_espi_sources
    ${_amerimine_tft_espi_lib} SOURCES)
  list(FILTER _amerimine_tft_espi_sources
    INCLUDE REGEX "/TFT_eSPI\\.cpp$")
  set_property(TARGET ${_amerimine_tft_espi_lib}
    PROPERTY SOURCES "${_amerimine_tft_espi_sources}")
endif()
""")

    # The hardware SHA implementation uses mbedTLS for its non-hot-path
    # arbitrary-length SHA-256 helper. Expose the IDF component headers to
    # the AmeriMine component through the proper target dependency.
    add_src_cmake(r"""
idf_component_get_property(_amerimine_main_lib amerimine COMPONENT_LIB)
idf_component_get_property(_amerimine_mbedtls_dir mbedtls COMPONENT_DIR)
if(_amerimine_main_lib AND _amerimine_mbedtls_dir)
  target_include_directories(${_amerimine_main_lib} PRIVATE
    "${_amerimine_mbedtls_dir}/mbedtls/tf-psa-crypto/include"
    "${_amerimine_mbedtls_dir}/mbedtls/include"
    "${_amerimine_mbedtls_dir}/port/include")
  if(TARGET idf::mbedtls)
    target_link_libraries(${_amerimine_main_lib} PUBLIC idf::mbedtls)
  endif()
endif()
""")

    # ricmoo/QRCode predates C23 and declares bool for C versions where it
    # was not a keyword. ESP-IDF 6 defaults C sources to C23; compile this
    # legacy C component as GNU C17 without changing its source.
    add_src_cmake(r"""
idf_component_get_property(_amerimine_qrcode_lib QRCode COMPONENT_LIB)
if(_amerimine_qrcode_lib)
  # ESP-IDF adds its default C23 flag globally; this target-level option
  # must appear after it because this legacy source is not C23-compatible.
  target_compile_options(${_amerimine_qrcode_lib} PRIVATE -std=gnu17)
endif()
""")

    cg.add_library(
        name="XPT2046_Touchscreen",
        version=None,
        repository="https://github.com/PaulStoffregen/XPT2046_Touchscreen.git",
    )
    cg.add_library("ricmoo/QRCode", "^0.0.1")

    # Arduino framework libraries disabled by ESPHome's selective compilation
    # are explicitly re-enabled where AmeriMine uses them.
    for library in (
        "Preferences",
        "FS",
        "SD",
        "SPI",
        "HTTPClient",
        "NetworkClientSecure",
        "SPIFFS",
        "WiFi",
    ):
        cg.add_library(library, None)
