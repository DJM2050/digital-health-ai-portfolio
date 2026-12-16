package org.bari.project36.security

import android.content.Context
import android.util.Base64

/**
 * Stores a short-lived demo sync token encrypted with a distinct Android Keystore key.
 * The token is never written to logs or BuildConfig. Production should use OIDC and
 * a managed token lifecycle rather than a static bearer token.
 */
class SyncTokenStore(context: Context) {
    private val preferences = context.getSharedPreferences("project36_sync_credentials", Context.MODE_PRIVATE)
    private val cipher = PayloadCipher("project36_sync_token_v1")

    fun save(token: String) {
        require(token.isNotBlank()) { "Token cannot be blank" }
        val encrypted = cipher.encrypt(token.trim())
        preferences.edit()
            .putString(KEY_TOKEN, Base64.encodeToString(encrypted, Base64.NO_WRAP))
            .apply()
    }

    fun read(): String? {
        val encoded = preferences.getString(KEY_TOKEN, null) ?: return null
        return try {
            cipher.decrypt(Base64.decode(encoded, Base64.NO_WRAP))
        } catch (_: Exception) {
            clear()
            null
        }
    }

    fun clear() {
        preferences.edit().remove(KEY_TOKEN).apply()
    }

    companion object {
        private const val KEY_TOKEN = "encrypted_bearer_token"
    }
}
