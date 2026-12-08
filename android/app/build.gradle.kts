plugins {
    id("com.android.application")
}

import java.util.Properties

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

    defaultConfig {
        applicationId = "com.mamoussa.aicouncil"
        minSdk = 23
        targetSdk = 34
        versionCode = appVersionCode
        versionName = appVersionName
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
            // PR validation can use the runner's disposable debug key. Production publication
            // is separately blocked unless the persistent owner key is present.
            if (ownerSigningAvailable) {
                signingConfig = signingConfigs.getByName("owner")
            }
        }
    }

    lint {
        abortOnError = true
        checkReleaseBuilds = false
    }
}
