package com.example.phonecamsender

import android.content.SharedPreferences
import android.view.View
import android.widget.*
import androidx.appcompat.app.AppCompatActivity

/** A panel inside MainActivity, so editing settings never backgrounds the camera. */
class SettingsPanel(private val activity: AppCompatActivity, private val prefs: SharedPreferences) {
    private val profile = spinner(R.id.profile, StreamSettings.profiles)
    private val resolution = spinner(R.id.resolution, StreamSettings.levels)
    private val rate = spinner(R.id.rate, listOf("Low · 500 ms", "Medium · 250 ms", "High · 120 ms"))
    private val quality = spinner(R.id.quality, listOf("Low · 35", "Medium · 55", "High · 75"))
    private var selected = 1
    private fun spinner(id: Int, choices: List<String>): Spinner = activity.findViewById<Spinner>(id).apply {
        adapter = ArrayAdapter(activity, android.R.layout.simple_spinner_dropdown_item, choices)
    }

    private fun Spinner.listen(change: (Int) -> Unit) {
        onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onNothingSelected(parent: AdapterView<*>) {}
            override fun onItemSelected(parent: AdapterView<*>, view: View?, position: Int, id: Long) {
                if (position == selectedItemPosition) change(position)
            }
        }
    }

    private fun select(index: Int) {
        selected = index
        profile.setSelection(index)
        activity.findViewById<TextView>(R.id.profileNote).text = listOf(
            "Fewer uploads for mostly still scenes.", "Everyday monitoring with moderate network use.",
            "More detail and faster uploads. Watch heat and battery use.", "Adjust each preference independently."
        )[index]
    }

    init {
        activity.findViewById<TextView>(R.id.version).text =
            "CamFlow v${BuildConfig.VERSION_NAME} · Build ${BuildConfig.VERSION_CODE}"
        profile.listen { index ->
            if (index != selected) {
                select(index)
                if (index < 3) listOf(resolution, rate, quality).forEach { it.setSelection(index) }
            }
        }
        listOf(resolution, rate, quality).forEach { spinner ->
            spinner.listen { if (it != selected) select(3) }
        }
    }

    fun open(description: String) {
        activity.findViewById<TextView>(R.id.savedDevice).text = description
        val settings = StreamSettings.load(prefs)
        resolution.setSelection(StreamSettings.levels.indexOf(settings.resolution))
        rate.setSelection(StreamSettings.levels.indexOf(settings.rate))
        quality.setSelection(StreamSettings.levels.indexOf(settings.quality))
        select(settings.profile)
    }

    fun values() = StreamSettings.load(prefs).copy(resolution = resolution.selectedItem.toString(),
        rate = StreamSettings.levels[rate.selectedItemPosition],
        quality = StreamSettings.levels[quality.selectedItemPosition])
}
