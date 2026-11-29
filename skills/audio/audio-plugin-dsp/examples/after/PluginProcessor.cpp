// Warm Saturator, JUCE processBlock fixed (same design as after/plugin.py).
#include "PluginProcessor.h"

void WarmSaturatorProcessor::prepareToPlay (double sampleRate, int maxBlock)
{
    toneCoeff = 1.0f - std::exp (-2.0f * juce::MathConstants<float>::pi * 8000.0f / (float) sampleRate);
    dcCoeff   = std::exp (-2.0f * juce::MathConstants<float>::pi * 5.0f / (float) sampleRate);
    // 20 ms glide for automation
    gainSmoothed.reset (sampleRate, 0.02);
    gainSmoothed.setCurrentAndTargetValue (gainParam->get());
    // memory reserved here, not in processBlock
    delay.prepare ({ sampleRate, (juce::uint32) maxBlock, 2 });
    delay.setMaximumDelayInSamples (kLookahead);
    delay.setDelay ((float) kLookahead);
    // host compensates the 64-sample lookahead
    setLatencySamples (kLookahead);
    std::fill (std::begin (toneState), std::end (toneState), 0.0f);
}

void WarmSaturatorProcessor::processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer&)
{
    // flush subnormals in the filter tails
    juce::ScopedNoDenormals noDenormals;
    const int n = buffer.getNumSamples();
    // std::atomic<float>* from getRawParameterValue
    const float drive = drive_->load();
    gainSmoothed.setTargetValue (gain_->load());
    const float bias = std::tanh (drive * 0.05f);

    for (int i = 0; i < n; ++i)
    {
        const float g = gainSmoothed.getNextValue();
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* x = buffer.getWritePointer (ch);
            delay.pushSample (ch, x[i]);
            float dry = delay.popSample (ch);
            float y = std::tanh (drive * (dry + 0.05f)) - bias;
            // state kept across blocks
            toneState[ch] += toneCoeff * (y - toneState[ch]);
            float hp = toneState[ch] - dcIn[ch] + dcCoeff * dcOut[ch];
            dcIn[ch] = toneState[ch]; dcOut[ch] = hp;
            x[i] = hp * g;
        }
    }
}
