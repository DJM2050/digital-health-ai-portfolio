plugins {
 id("com.android.application")
 id("org.jetbrains.kotlin.android")
 id("com.google.devtools.ksp")
}
val configuredSyncBaseUrl = providers.gradleProperty("syncBaseUrl").orElse("https://example.invalid").get()
android {
 namespace = "org.bari.project36"
 compileSdk = 35
 defaultConfig {
  applicationId = "org.bari.project36"
  minSdk = 26
  targetSdk = 35
  versionCode = 1
  versionName = "0.1.0"
  testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
  buildConfigField("String", "SYNC_BASE_URL", "\"$configuredSyncBaseUrl\"")
 }
 buildFeatures { buildConfig = true }
 compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
 kotlinOptions { jvmTarget = "17" }
 testOptions { unitTests.isReturnDefaultValues = true }
}
ksp { arg("room.schemaLocation", "$projectDir/schemas") }
dependencies {
 implementation("androidx.core:core-ktx:1.15.0")
 implementation("androidx.appcompat:appcompat:1.7.0")
 implementation("androidx.activity:activity-ktx:1.10.0")
 implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
 implementation("androidx.work:work-runtime-ktx:2.10.0")
 implementation("androidx.room:room-runtime:2.6.1")
 implementation("androidx.room:room-ktx:2.6.1")
 ksp("androidx.room:room-compiler:2.6.1")
 testImplementation("junit:junit:4.13.2")
 testImplementation("org.jetbrains.kotlin:kotlin-test:2.0.21")
 androidTestImplementation("androidx.test:runner:1.6.2")
 androidTestImplementation("androidx.test:core-ktx:1.6.1")
 androidTestImplementation("androidx.test.ext:junit-ktx:1.2.1")
}
