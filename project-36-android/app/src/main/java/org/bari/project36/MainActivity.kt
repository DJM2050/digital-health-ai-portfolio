package org.bari.project36
import android.os.Bundle
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.room.Room
import kotlinx.coroutines.launch
import org.bari.project36.data.*
import org.bari.project36.security.PayloadCipher
import org.bari.project36.security.SyncTokenStore
import org.bari.project36.sync.SyncWorker

class MainActivity : AppCompatActivity() {
 private lateinit var repository: EncounterRepository
 private lateinit var status: TextView
 override fun onCreate(savedInstanceState: Bundle?) {
  super.onCreate(savedInstanceState)
  val db = Room.databaseBuilder(applicationContext, LocalDatabase::class.java, "project36.db").build()
  repository = EncounterRepository(db, PayloadCipher())
  val layout = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(40, 48, 40, 40) }
  layout.addView(TextView(this).apply { text = "Community Health Workflow — Demonstration"; textSize = 22f })
  layout.addView(TextView(this).apply { text = "Synthetic records only. Capture works offline; synchronization runs when connectivity returns."; textSize = 14f })
  layout.addView(TextView(this).apply { text = "Sync access token (demo environment)"; textSize = 14f })
  val tokenInput = EditText(this).apply {
   hint = "Paste short-lived test bearer token"
   inputType = android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD
  }
  layout.addView(tokenInput)
  layout.addView(Button(this).apply {
   text = "Securely save sync token"
   setOnClickListener {
    val token = tokenInput.text.toString()
    if (token.isBlank()) {
     status.text = "Enter a test token before saving."
    } else {
     SyncTokenStore(this@MainActivity).save(token)
     tokenInput.text?.clear()
     status.text = "Sync token encrypted and saved on this device."
    }
   }
  })
  status = TextView(this).apply { textSize = 16f; text = "Loading local records…" }; layout.addView(status)
  layout.addView(Button(this).apply {
   text = "Capture synthetic home-visit record"
   setOnClickListener { lifecycleScope.launch {
    val id = java.util.UUID.randomUUID().toString()
    repository.capture(EncounterDraft(id, "HOME_VISIT", "DEMO_FACILITY_01", System.currentTimeMillis(),
     """{"visitType":"routine_follow_up","clientReference":"SYNTHETIC-001","notes":"Demonstration data only"}"""))
    SyncWorker.enqueue(this@MainActivity); status.text = "Saved locally. Sync queued. Record: $id"
   } }
  })
  layout.addView(Button(this).apply { text = "Retry synchronization"; setOnClickListener { SyncWorker.enqueue(this@MainActivity) } })
  lifecycleScope.launch {
   repository.observe().collect { rows ->
    val pending = rows.count { it.state == "PENDING" }; val conflicts = rows.count { it.state == "CONFLICT" }; val synced = rows.count { it.state == "SYNCED" }
    status.text = "Local records: ${rows.size}\nPending: $pending | Synced: $synced | Conflicts: $conflicts"
   }
  }
  setContentView(layout)
 }
}
