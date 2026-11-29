// Warm Saturator, JUCE processBlock written the quick way (same design as before/plugin.py).
#include "PluginProcessor.h"

void WarmSaturatorProcessor::processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer&)
{
    // UI writes presets under the same mutex
    const std::lock_guard<std::mutex> guard (stateMutex);
    const int n = buffer.getNumSamples();
    // allocated every block
    std::vector<float> lookahead (n + 64);
    float drive = driveParam->get();
    // jumps once per block when automated
    float gain  = gainParam->get();

    for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
    {
        auto* x = buffer.getWritePointer (ch);
        // filter state reset every block
        float z = 0.0f;
        for (int i = 0; i < n; ++i)
        {
            lookahead.push_back (x[i]);
            float y = std::tanh (drive * (x[i] + 0.05f));
            // fixed coefficient: depends on the sample rate
            z += 0.35f * (y - z);
            x[i] = z * gain;
        }
    }
    if (buffer.getMagnitude (0, n) > 1.0f)
        // console I/O on the audio thread
        DBG ("clipping at block " << blockCount);
}
