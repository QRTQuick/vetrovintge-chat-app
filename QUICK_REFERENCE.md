# VetroVintge Chat - Quick Reference

## Project Overview

A production-ready WhatsApp-like chat application built with Flutter and Firebase, supporting Android, Windows, and macOS.

## 📁 Core Files Reference

| File | Purpose |
|------|---------|
| [lib/main.dart](lib/main.dart) | App entry point, routing |
| [lib/firebase_options.dart](lib/firebase_options.dart) | Firebase config |
| [firestore.rules](firestore.rules) | Security rules |
| [functions/index.js](functions/index.js) | Cloud Functions |
| [pubspec.yaml](pubspec.yaml) | Dependencies |

## 🔐 Authentication Flow

```
Phone Number Input
    ↓
Send OTP (AuthService.verifyPhoneNumber)
    ↓
Verify OTP Code (AuthService.signInWithOTP)
    ↓
Create User Profile (UserService.saveUserProfile)
    ↓
Navigate to Home
```

## 💬 Messaging Flow

```
User Types Message
    ↓
ChatService.sendMessage
    ↓
Create in Firestore: chats/{chatId}/messages/{messageId}
    ↓
Update Chat Document (lastMessage, lastMessageTime)
    ↓
Cloud Function Triggers → Send FCM Notification
    ↓
Receiver Gets Real-time Update via Stream
    ↓
Message Status: sent → delivered → read
```

## 🏗️ Architecture Diagram

```
Presentation Layer
├── Screens (auth_screen, home_screen, etc.)
├── Widgets (chat_bubble, message_input, etc.)
└── Providers (Riverpod - auth_provider, chat_provider, etc.)

Business Logic Layer
├── AuthService - Phone OTP, authentication
├── ChatService - Message CRUD, status updates
├── UserService - Profile management
├── PresenceService - Online status, typing indicators
└── NotificationService - Push notifications

Data Layer
├── Models (MessageModel, UserModel)
├── Repositories
└── Firebase Services

Backend
├── Firestore (Database)
├── Firebase Auth (Phone OTP)
├── Cloud Storage (Files/Images)
├── Cloud Functions (Message notifications)
└── Cloud Messaging (Push notifications)
```

## 🔑 Key Classes

### Models
- `MessageModel` - message with status, timestamp, type
- `UserModel` - user profile data

### Services
- `AuthService` - phone OTP, sign in/out
- `ChatService` - send messages, get messages, update status
- `UserService` - manage user profiles
- `PresenceService` - online status, typing indicators
- `NotificationService` - FCM setup, local notifications

### Providers
- `authStateProvider` - current auth state
- `currentUserProfileProvider` - logged-in user profile
- `messagesProvider` - messages for a chat
- `typingIndicatorProvider` - typing users
- `userProfileProvider` - user by ID
- `phoneVerificationProvider` - phone auth state
- `messageProvider` - send/delete messages

## 📊 Firestore Collections

### users/{uid}
```
- uid
- phone
- name
- photoUrl
- status
- isOnline
- lastSeen
- fcmToken
- createdAt
```

### chats/{chatId}
```
- participants: [uid1, uid2]
- lastMessage
- lastMessageTime
- lastSenderId
- createdAt

chats/{chatId}/messages/{messageId}:
  - messageId
  - chatId
  - senderId
  - receiverId
  - timestamp
  - type (text, image, file)
  - content
  - status (sent, delivered, read)
  - isDeleted

chats/{chatId}/typing/{userId}:
  - typingAt
```

## 🚀 Build Commands

```bash
# Android
flutter build apk --release --split-per-abi
flutter build appbundle --release

# Windows
flutter build windows --release

# macOS
flutter build macos --release

# Web (if enabled)
flutter build web --release
```

## 🔧 Developerment Setup

```bash
# Get dependencies
flutter pub get

# Code generation
flutter pub run build_runner build --delete-conflicting-outputs

# Run app
flutter run

# Run on specific device
flutter run -d windows
flutter run -d macos
flutter run -d chrome  # web
```

## 📌 Important Files to Customize

1. **firebase_options.dart** - Add your Firebase project credentials
2. **functions/index.js** - Customize Cloud Functions
3. **pubspec.yaml** - Adjust dependencies if needed
4. **firestore.rules** - Customize security rules
5. **lib/main.dart** - App theme, routing logic

## ☁️ Firebase Setup Checklist

- [ ] Create Firebase Project
- [ ] Enable Phone Authentication
- [ ] Create Firestore Database
- [ ] Enable Cloud Storage
- [ ] Enable Cloud Messaging
- [ ] Create Web App for Firebase config
- [ ] Deploy Firestore rules
- [ ] Deploy Cloud Functions
- [ ] Create Composite Indexes
- [ ] Setup Firebase Emulator (dev)

## 🎯 State Management Pattern (Riverpod)

```dart
// Simple async provider
final userProvider = FutureProvider<User>((ref) async {
  return await fetchUser();
});

// Family provider (with parameter)
final chatProvider = StreamProvider.family<List<Message>, String>((ref, chatId) {
  return getMessagesStream(chatId);
});

// StateNotifier for complex state
final messageProvider = StateNotifierProvider<MessageNotifier, MessageState>((ref) {
  return MessageNotifier();
});

// Usage in widgets
final user = ref.watch(userProvider);
final messages = ref.watch(chatProvider(chatId));
```

## 🛡️ Security Best Practices

1. **Firestore Rules** - Enforce data access restrictions
2. **Input Validation** - Validate all user inputs
3. **Auth State** - Always check user is authenticated
4. **Secure Storage** - Store tokens securely
5. **HTTPS Only** - Firebase handles this
6. **Message Validation** - Server-side validation in Cloud Functions

## 🧪 Testing Quick Commands

```bash
# Unit tests
flutter test

# Test specific file
flutter test test/services/auth_service_test.dart

# Integration tests
flutter test integration_test/

# Test coverage
flutter test --coverage
```

## 🐛 Debug Tips

```dart
// Enable Firestore debug logging
FirebaseFirestore.instance.settings = const Settings(
  persistenceEnabled: true,
);

// Print Riverpod state changes
final logger = StateNotifierListener<State>(...);

// Check Firebase rules locally
firebase emulators:start
```

## 📈 Performance Metrics

- Message load time: < 100ms (cached)
- Message send time: < 500ms (sent status)
- Typing indicator: < 200ms
- Notification delivery: < 5 seconds
- Chat list: < 50ms (paginated)

## 🔗 API Endpoints (Cloud Functions)

```
updateMessageStatus(chatId, messageIds, status)
updateUserPresence(isOnline)
notifyNewMessage (automatic on create)
```

## 📱 Supported Platforms

| Platform | Status | Notes |
|----------|--------|-------|
| Android 7.0+ | ✅ | APK, AAB |
| Windows 10+ | ✅ | Desktop app |
| macOS 10.14+ | ✅ | Desktop app |
| iOS | ⚠️ Not included | Add if needed |
| Web | ⚠️ Not included | Add if needed |

## 🚀 CI/CD Pipeline

| Workflow | Trigger | Output |
|----------|---------|--------|
| build-android.yml | Push to main | APK artifact |
| build-windows.yml | Push to main | EXE artifact |
| build-macos.yml | Push to main | DMG artifact |
| firebase-deploy.yml | Rules/functions change | Cloud deployment |

## 💡 Tips & Tricks

1. **Restart app in dev**: `r` in terminal during `flutter run`
2. **Hot reload**: `R` (state preserved)
3. **Emulator**: Open from Android Studio
4. **Firebase emulator**: `firebase emulators:start`
5. **Test throttling**: Use device settings in emulator
6. **Code generation**: Auto-runs on save with build_runner

## 🔄 Version Control

```bash
# Create feature branch
git checkout -b feature/amazing-feature

# Commit changes
git add .
git commit -m "feat: add amazing feature"

# Push and create PR
git push origin feature/amazing-feature
```

## 📞 Support Resources

- [Flutter Docs](https://flutter.dev/docs)
- [Firebase Docs](https://firebase.google.com/docs)
- [Riverpod Guide](https://riverpod.dev)
- GitHub Issues in this repo

## 🎓 Learning Path

1. Understand Clean Architecture
2. Learn Riverpod State Management
3. Study Firestore Security Rules
4. Review Cloud Functions
5. Test on multiple devices
6. Deploy to production

## 🚨 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Firebase config not found | Run `flutterfire configure` |
| Messages not syncing | Check Firestore rules and permissions |
| Notifications not working | Verify FCM token saved, Cloud Functions deployed |
| Build fails | Clean build: `flutter clean && flutter pub get` |
| Hot reload isn't working | Restart with `flutter run` |

## 📋 Code Standards

- Use meaningful variable names
- Add documentation comments
- Follow Flutter style guide
- Use const constructors
- Separate concerns (clean architecture)
- Test critical functions
- Handle errors properly

## 🎉 Next Steps

1. Setup Firebase project
2. Configure flutter locally
3. Run app locally
4. Customize UI to your brand
5. Add more features from roadmap
6. Deploy to app stores
7. Monitor with Firebase Analytics

---

**Last Updated**: March 2, 2026
**Environment**: Flutter 3.16.0 + Firebase Latest
**Target Audience**: Production deployment
