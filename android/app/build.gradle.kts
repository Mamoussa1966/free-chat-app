import java.util.Properties

plugins {
    id("com.android.application")
}

val versionProperties = Properties().also { properties ->
    file("../version.properties").inputStream().use { input ->
        properties.load(input)
    }
}
val appVersionCode = providers.gradleProperty("appVersionCode")
    .orElse(versionProperties.getProperty("appVersionCode"))
    .get()
    .toInt()
val appVersionName = providers.gradleProperty("appVersionName")
    .orElse(versionProperties.getProperty("appVersionName"))
    .get()

val signingStoreFilePath = System.getenv("ANDROID_SIGNING_STORE_FILE")
val signingStorePasswordValue = System.getenv("ANDROID_SIGNING_STORE_PASSWORD")
val signingKeyAliasValue = System.getenv("ANDROID_SIGNING_KEY_ALIAS")
val signingKeyPasswordValue = System.getenv("ANDROID_SIGNING_KEY_PASSWORD")
val ownerSigningAvailable =
    !signingStoreFilePath.isNullOrBlank() &&
    !signingStorePasswordValue.isNullOrBlank() &&
    !signingKeyAliasValue.isNullOrBlank() &&
    !signingKeyPasswordValue.isNullOrBlank() &&
    file(signingStoreFilePath).isFile

android {
    namespace = "com.mamoussa.aicouncil"
    compileSdk = 35

    buildFeatures {
        buildConfig = true
    }

    defaultConfig {
        applicationId = "com.mamoussa.aicouncil"
        minSdk = 23
        targetSdk = 34
        versionCode = appVersionCode
        versionName = appVersionName
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    signingConfigs {
        if (ownerSigningAvailable) {
            create("owner") {
                storeFile = file(signingStoreFilePath!!)
                storePassword = signingStorePasswordValue
                keyAlias = signingKeyAliasValue
                keyPassword = signingKeyPasswordValue
            }
        }
    }

    buildTypes {
        debug {
            applicationIdSuffix = ""
            versionNameSuffix = ""
            // The debug variant remains available for local development only.
            if (ownerSigningAvailable) {
                signingConfig = signingConfigs.getByName("owner")
            }
        }

        release {
            // Public APKs must never be debuggable. Keep minification off until
            // explicit shrinker rules and a separate minified-build acceptance exist.
            isDebuggable = false
            isMinifyEnabled = false
            signingConfig = if (ownerSigningAvailable) {
                signingConfigs.getByName("owner")
            } else {
                // PR validation signs the non-debuggable Release variant with the
                // runner's disposable key; only Production publication has owner signing.
                signingConfigs.getByName("debug")
            }
        }
    }

    lint {
        abortOnError = true
        checkReleaseBuilds = false
    }
}


dependencies {
    implementation("androidx.work:work-runtime:2.10.1")
    androidTestImplementation("androidx.test:runner:1.6.2")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
}
