package org.bari.project36.security
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Encrypts synthetic workflow payloads before Room persistence. */
class PayloadCipher(private val alias: String = "project36_payload_v1") {
 private val transformation = "AES/GCM/NoPadding"
 private fun key(): SecretKey {
  val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
  (store.getKey(alias, null) as? SecretKey)?.let { return it }
  val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
  generator.init(KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
   .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
   .setRandomizedEncryptionRequired(true).build())
  return generator.generateKey()
 }
 fun encrypt(plainText: String): ByteArray {
  val cipher = Cipher.getInstance(transformation); cipher.init(Cipher.ENCRYPT_MODE, key())
  val encrypted = cipher.doFinal(plainText.toByteArray(Charsets.UTF_8))
  return byteArrayOf(cipher.iv.size.toByte()) + cipher.iv + encrypted
 }
 fun decrypt(blob: ByteArray): String {
  require(blob.isNotEmpty()) { "Encrypted payload is empty" }
  val ivSize = blob[0].toInt() and 0xff
  require(ivSize in 12..16 && blob.size > 1 + ivSize) { "Encrypted payload is malformed" }
  val iv = blob.copyOfRange(1, 1 + ivSize); val ciphertext = blob.copyOfRange(1 + ivSize, blob.size)
  val cipher = Cipher.getInstance(transformation); cipher.init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, iv))
  return cipher.doFinal(ciphertext).toString(Charsets.UTF_8)
 }
}
