#include <Arduino.h>
#include "sha256_s3_dma.h"
#include <psa/crypto.h>
#include <string.h>

void sha256_s3_dma_test() {
    Serial.println("[SHA-DMA] Starting Self-Test (PSA SHA-256)...");

    const char *inputs[] = { "", "abc" };
    const char *expected[] = {
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    };

    psa_status_t init_status = psa_crypto_init();
    if (init_status != PSA_SUCCESS) {
        Serial.printf("[SHA-DMA] PSA initialization failed: %d\n",
                      static_cast<int>(init_status));
        return;
    }

    for (int i = 0; i < 2; i++) {
        unsigned char output[32] = {};
        size_t output_length = 0;
        psa_status_t status = psa_hash_compute(
            PSA_ALG_SHA_256,
            reinterpret_cast<const unsigned char *>(inputs[i]),
            strlen(inputs[i]),
            output,
            sizeof(output),
            &output_length
        );
        if (status != PSA_SUCCESS || output_length != sizeof(output)) {
            Serial.printf("[SHA-DMA] Test failed, PSA status: %d\n",
                          static_cast<int>(status));
            continue;
        }

        char buf[65] = {};
        for (int j = 0; j < 32; j++) {
            sprintf(buf + j * 2, "%02x", output[j]);
        }

        bool match = strcmp(buf, expected[i]) == 0;
        Serial.printf("[SHA-DMA] Test '%s': %s %s\n",
                      inputs[i], buf, match ? "PASS" : "FAIL");
        if (!match) {
            Serial.printf("Expected: %s\n", expected[i]);
        }
    }
}
void sha256_s3_dma_init() {
    Serial.println("[SHA-DMA] Initializing...");
    sha256_s3_dma_test();
}
