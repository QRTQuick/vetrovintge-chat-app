import 'package:cloud_firestore/cloud_firestore.dart';

class FirestoreService {
  final FirebaseFirestore _db = FirebaseFirestore.instance;

  CollectionReference usersCollection() => _db.collection('users');
  CollectionReference chatsCollection() => _db.collection('chats');

  // Additional helpers like getChatMessages, sendMessage etc.
}
