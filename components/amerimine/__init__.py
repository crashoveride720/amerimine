import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID

DEPENDENCIES = ["wifi"]

amerimine_ns = cg.esphome_ns.namespace("amerimine")
AmeriMineComponent = amerimine_ns.class_("AmeriMineComponent", cg.Component)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(AmeriMineComponent),
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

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
        "AmeriMine",
        "https://github.com/crashoveride720/amerimine.git#esphome-integration",
    )

    # Existing firmware dependencies.
    cg.add_library("ArduinoJson", "^6.21.5")
    cg.add_library("WiFiManager", "https://github.com/tzapu/WiFiManager.git#v2.0.17")
    cg.add_library("OneButton", "^2.5.0")
    cg.add_library("NTPClient", "^3.2.1")
    cg.add_library("OpenFontRender", "https://github.com/takkaO/OpenFontRender.git#v1.2")
    cg.add_library("TFT_eSPI", "^2.5.43")
    cg.add_library(
        "XPT2046_Touchscreen",
        "https://github.com/PaulStoffregen/XPT2046_Touchscreen.git",
    )
    cg.add_library("QRCode", "^0.0.1")

    # Arduino framework libraries disabled by ESPHome's selective compilation
    # are explicitly re-enabled where AmeriMine uses them.
    for library in (
        "Preferences",
        "FS",
        "SD",
        "SPI",
        "DNSServer",
        "WebServer",
        "HTTPClient",
        "NetworkClientSecure",
        "ArduinoOTA",
        "ESPmDNS",
        "Update",
    ):
        cg.add_library(library, None)
