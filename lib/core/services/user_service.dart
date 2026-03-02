import 'package:cloud_firestore/cloud_firestore.dart';
import '../../data/models/user_model.dart';

class UserService {
  final FirebaseFirestore _db = FirebaseFirestore.instance;

  /// Save user profile
  Future<void> saveUserProfile({
    required String uid,
    required String phone,
    required String name,
    required String photoUrl,
  }) async {
    await _db.collection('users').doc(uid).set({
      'uid': uid,
      'phone': phone,
      'name': name,
      'photoUrl': photoUrl,
      'status': '',
      'isOnline': true,
      'lastSeen': FieldValue.serverTimestamp(),
      'createdAt': FieldValue.serverTimestamp(),
    });
  }

  /// Get user by UID
  Future<UserModel?> getUserById(String uid) async {
    final doc = await _db.collection('users').doc(uid).get();
    if (doc.exists) {
      return UserModel.fromMap(doc.data() as Map<String, dynamic>);
    }
    return null;
  }

  /// Get user stream
  Stream<UserModel?> getUserStream(String uid) {
    return _db.collection('users').doc(uid).snapshots().map((doc) {
      if (doc.exists) {
        return UserModel.fromMap(doc.data() as Map<String, dynamic>);
      }
      return null;
    });
  }

  /// Search users by phone
  Future<List<UserModel>> searchUsersByPhone(String phone) async {
    final snapshot = await _db
        .collection('users')
        .where('phone', isEqualTo: phone)
        .limit(1)
        .get();

    return snapshot.docs
        .map((doc) => UserModel.fromMap(doc.data() as Map<String, dynamic>))
        .toList();
  }

  /// Update user status
  Future<void> updateUserStatus({
    required String uid,
    required String status,
  }) async {
    await _db.collection('users').doc(uid).update({'status': status});
  }

  /// Update user profile picture
  Future<void> updateUserProfilePicture({
    required String uid,
    required String photoUrl,
  }) async {
    await _db.collection('users').doc(uid).update({'photoUrl': photoUrl});
  }
}
